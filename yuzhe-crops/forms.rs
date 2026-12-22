// Independent behaviour port of the two morph packs that follow the crop
// critters in the Fool pack: `thefool_boss_companions_morph-0.2.1` and
// `thefool_dark_doppelganger_morph-0.1.5`.
//
// Both packs hang their active skills on a morph identity and give every skill
// the same 3-second shared cooldown, so this module keeps one cooldown per
// actor instead of one per skill. The pack's own unlock flow (kill the boss,
// then pick the identity in the morph screen) is NOT ported: `/yuzhe_form`
// stands in for it, exactly like `/yuzhe_morph` does for the critters, and
// `/yuzhe_act` still refuses a skill that belongs to another form.
//
// Numbers live in `yuzhe_crop_skills_engine::packs`; this file only does the
// world work through Horizon's authoritative calls.
use std::collections::HashMap;
use std::path::PathBuf;
use std::sync::{Arc, Mutex, OnceLock};

use horizon_client::mod_api::{ItemStack, NativeCommand, NativeEffect, NativeServerPlayer, ParticleOptions, ParticleType};
use horizon_client::mobs::Damage;
use horizon_client::text::Text;
use horizon_core::random::RandomSource;
use yuzhe_crop_skills_engine::flight::{DIVE_HIT_FRAME, WingImpulse, in_dive_sweep, look_vector};
use yuzhe_crop_skills_engine::packs::{
    PackSkill, Refusal, SharedGate, SpudLease, SpudOutcome, SPUD_CREATURES,
    SPUD_EXPLOSION_DELAY, SPUD_LEVEL_CAP, SPUD_LIFETIME, SPUD_OWNER_CAP, SPUD_RESOURCES,
    SPUD_REWARD_COUNT,
};

const MOD_ID: &str = "yuzhe_crop_skills";
const ROOT_FORM: &str = "yuzhe_form";
const ROOT_ACT: &str = "yuzhe_act";
const OP_LEVEL: u8 = 2;

/// Every damaging hit in both packs goes through this damage source.
const ATTACK: &str = "minecraft:player_attack";

/// The six morphs these two packs define.
#[derive(Clone, Copy, Debug, Eq, PartialEq)]
enum Form {
    Witherite,
    Warling,
    GuardiansHatchling,
    Dragon,
    MiniSpud,
    DarkDoppelganger,
}

impl Form {
    const ALL: [Form; 6] = [
        Form::Witherite,
        Form::Warling,
        Form::GuardiansHatchling,
        Form::Dragon,
        Form::MiniSpud,
        Form::DarkDoppelganger,
    ];

    fn word(self) -> &'static str {
        match self {
            Form::Witherite => "witherite",
            Form::Warling => "warling",
            Form::GuardiansHatchling => "guardians_hatchling",
            Form::Dragon => "dragon",
            Form::MiniSpud => "mini_spud",
            Form::DarkDoppelganger => "doppelganger",
        }
    }

    fn id(self) -> &'static str {
        match self {
            Form::Witherite => "boss_companions:witherite",
            Form::Warling => "boss_companions:warling",
            Form::GuardiansHatchling => "boss_companions:guardians_hatchling",
            Form::Dragon => "boss_companions:dragon",
            Form::MiniSpud => "boss_companions:mini_spud",
            Form::DarkDoppelganger => "darkdoppelganger:dark_doppelganger",
        }
    }

    fn label(self) -> &'static str {
        match self {
            Form::Witherite => "凋零灵",
            Form::Warling => "战争灵",
            Form::GuardiansHatchling => "守望幼体",
            Form::Dragon => "龙翼",
            Form::MiniSpud => "小土豆",
            Form::DarkDoppelganger => "黑暗二重身",
        }
    }

    /// `None` covers unknown words; callers test the off words themselves.
    fn from_word(word: &str) -> Option<Form> {
        let word = match word {
            "dark_doppelganger" => "doppelganger",
            "guardians" => "guardians_hatchling",
            "spud" => "mini_spud",
            other => other,
        };
        Form::ALL
            .into_iter()
            .find(|form| form.word() == word || form.id() == word)
    }

    /// The form that owns this skill, read off the skill's own form id.
    fn of_skill(skill: PackSkill) -> Option<Form> {
        let id = skill.form_id();
        let short = id.rsplit(':').next().unwrap_or(id);
        Form::from_word(short)
    }
}

/// One actor's shared cooldown, its chosen form and the creatures it owns.
struct Slot {
    gate: SharedGate,
    last_tick: u64,
    form: Option<Form>,
    /// The one mirror minion the doppelganger pack allows to exist.
    minion: Option<u32>,
    /// The server tick when a rolled poisonous-potato blast reaches its hit frame.
    spud_blast: Option<(String, u64)>,
    wing_action: Option<WingAction>,
    /// The managed wither skulls the assault skill keeps, with the tick each
    /// one expires at (the pack's heads live 300 ticks).
    heads: Vec<(u32, u64)>,
}

struct WingAction {
    kind: WingImpulse,
    dimension: String,
    cast_at: u64,
    entity_id: i32,
}

impl Slot {
    fn new(now_tick: u64) -> Self {
        Self {
            gate: SharedGate::default(),
            last_tick: now_tick,
            form: None,
            minion: None,
            spud_blast: None,
            wing_action: None,
            heads: Vec::new(),
        }
    }
}

type Players = HashMap<(PathBuf, u128), Slot>;
static PLAYERS: OnceLock<Mutex<Players>> = OnceLock::new();

fn players() -> &'static Mutex<Players> {
    PLAYERS.get_or_init(|| Mutex::new(HashMap::new()))
}

fn reply(game: &mut super::Game<'_>, message: impl Into<String>) {
    game.native_feedback(Text::literal(message.into()));
}

/// Accepts the full name (`warling_heavy_punch`) or the pack's short one
/// (`heavy_punch`), because every skill already carries its form in the name.
fn word_of(skill: &str) -> Option<PackSkill> {
    let key = skill.trim().replace('-', "_");
    let suffix = format!("_{key}");
    let squashed = key.replace('_', "");
    PackSkill::ALL.into_iter().find(|candidate| {
        let name = candidate.name();
        name == key || name.ends_with(&suffix) || name.replace('_', "") == squashed
    })
}

pub(crate) fn register(game: &mut super::Game<'_>, commands: &mut Vec<NativeCommand>) {
    if game.native_on(MOD_ID) {
        commands.push(NativeCommand::op("yuzhe_form <form:word>", OP_LEVEL));
        commands.push(NativeCommand::op("yuzhe_act <skill:word>", OP_LEVEL));
    }
}

/// Returns true when the command belonged to this module, so the crop runtime
/// can stay out of the way.
pub(crate) fn perform(
    game: &mut super::Game<'_>,
    player: &NativeServerPlayer,
    command: &str,
    ran: &mut bool,
) -> bool {
    if *ran || !game.native_on(MOD_ID) {
        return false;
    }
    let mut words = command.split_whitespace();
    let Some(root) = words.next() else {
        return false;
    };
    if root != ROOT_FORM && root != ROOT_ACT {
        return false;
    }
    *ran = true;
    if player.permission < OP_LEVEL || player.game_mode == 3 || player.health <= 0.0 {
        reply(
            game,
            "[愚者 Rust] 仅允许存活、非旁观模式的管理员使用。形态只能由本命令临时指定，原包的解锁流程尚未移植。",
        );
        return true;
    }
    let Some(world_dir) = game.native_world_dir() else {
        reply(game, "[愚者 Rust] 没有可用的权威世界。");
        return true;
    };
    let Some(clock) = game.native_clock() else {
        reply(game, "[愚者 Rust] 无法读取世界 tick，未修改世界。");
        return true;
    };
    let Ok(now_tick) = u64::try_from(clock.game_time) else {
        reply(game, "[愚者 Rust] 世界 tick 非法，未修改世界。");
        return true;
    };
    let Ok(mut states) = players().try_lock() else {
        reply(game, "[愚者 Rust] 技能正在结算或状态锁不可用，本次未施放。");
        return true;
    };
    let slot = states
        .entry((world_dir, player.uuid))
        .or_insert_with(|| Slot::new(now_tick));
    if now_tick < slot.last_tick {
        // The world came back from an older save; stamps from the old epoch
        // must not lock the skills until the clock catches up.
        *slot = Slot::new(now_tick);
    }
    slot.last_tick = now_tick;

    if root == ROOT_FORM {
        match words.next() {
            None => {
                let current = describe(slot.form);
                reply(
                    game,
                    format!(
                        "[愚者 Rust] 当前形态：{current}。用法：/yuzhe_form witherite|warling|guardians_hatchling|dragon|mini_spud|doppelganger|off"
                    ),
                );
            }
            Some("off") | Some("none") | Some("human") => {
                slot.form = None;
                slot.wing_action = None;
                reply(game, "[愚者 Rust] 已解除变身。");
            }
            Some(word) => match Form::from_word(word) {
                Some(form) => {
                    slot.form = Some(form);
                    if form != Form::Dragon {
                        slot.wing_action = None;
                    }
                    reply(
                        game,
                        format!(
                            "[愚者 Rust] 已变身为{}（{}）。这是开发入口，原包靠击败 Boss 后解锁形态。",
                            form.label(),
                            form.id()
                        ),
                    );
                }
                None => reply(
                    game,
                    format!(
                        "[愚者 Rust] 没有这种形态：{word}。可用：witherite warling guardians_hatchling dragon mini_spud doppelganger off"
                    ),
                ),
            },
        }
        return true;
    }

    let Some(skill) = words.next().and_then(word_of) else {
        reply(
            game,
            "[愚者 Rust] 用法：/yuzhe_act <技能>，例如 heavy_punch、echo_shockwave、life_drain、doppel_portal。",
        );
        return true;
    };
    let needed = Form::of_skill(skill);
    if needed.is_none() || needed != slot.form {
        let needed_label = needed.map(|form| form.label()).unwrap_or("别的形态");
        reply(
            game,
            format!(
                "[愚者 Rust] {} 属于{needed_label}的形态，当前形态是{}；未触发共享冷却。",
                skill.name(),
                describe(slot.form)
            ),
        );
        return true;
    }
    let ready_at = match slot.gate.begin(now_tick) {
        Ok(ready) => ready,
        Err(Refusal::CoolingDown { ready_at }) => {
            let left = slot.gate.remaining(now_tick).max(1);
            reply(
                game,
                format!(
                    "[愚者 Rust] 变身技能共享冷却中，还剩 {left} tick（约 {} 秒，到 tick {ready_at}）。",
                    left.div_ceil(20)
                ),
            );
            return true;
        }
        Err(Refusal::CooldownOverflow) => {
            reply(
                game,
                "[愚者 Rust] 世界 tick 太大，冷却戳会溢出，本次未施放。",
            );
            return true;
        }
    };
    let dimension = player.dimension.to_string();
    match cast(game, slot, player, &dimension, skill, now_tick) {
        Ok(outcome) => {
            slot.gate.commit(ready_at);
            reply(game, outcome);
        }
        // A refusal that never touched the world: said out loud, no cooldown.
        Err(outcome) => reply(game, outcome),
    }
    true
}

fn describe(form: Option<Form>) -> String {
    match form {
        Some(form) => format!("{}（{}）", form.label(), form.id()),
        None => "未变身".to_string(),
    }
}

/// The eye position most of the pack's cones and shots measure from.
fn eye(player: &NativeServerPlayer) -> [f64; 3] {
    [
        player.position[0],
        player.position[1] + f64::from(player.eye_height),
        player.position[2],
    ]
}

/// Unit horizontal direction the player looks along.
fn facing(yaw: f32) -> (f64, f64) {
    let yaw = f64::from(yaw).to_radians();
    (-yaw.sin(), yaw.cos())
}

fn kind_is_target(game: &mut super::Game<'_>, id: u32) -> bool {
    let Some(reference) = game.native_entity(id) else {
        return false;
    };
    let Some(kind) = game.native_entity_kind(reference) else {
        return false;
    };
    !(kind.contains(":item")
        || kind.contains(":experience_orb")
        || kind.contains(":player")
        || kind.contains(":arrow"))
}

fn distance2(a: [f64; 3], b: [f64; 3]) -> f64 {
    let dx = a[0] - b[0];
    let dy = a[1] - b[1];
    let dz = a[2] - b[2];
    dx * dx + dy * dy + dz * dz
}

fn nearest_first(found: &mut Vec<(u32, [f64; 3])>, origin: [f64; 3], limit: usize) {
    found.sort_by(|a, b| {
        let da = distance2(a.1, origin);
        let db = distance2(b.1, origin);
        da.partial_cmp(&db).unwrap_or(std::cmp::Ordering::Equal)
    });
    found.truncate(limit);
}

/// The pack's `findNearestAhead`: everything within `width` of the sight line,
/// up to `range` ahead, nearest first, capped at `limit`.
fn targets_ahead(
    game: &mut super::Game<'_>,
    dimension: &str,
    origin: [f64; 3],
    yaw: f32,
    range: f64,
    width: f64,
    limit: usize,
) -> Vec<(u32, [f64; 3])> {
    let (fx, fz) = facing(yaw);
    let pad = width.max(0.5);
    let min = [
        origin[0].min(origin[0] + fx * range) - pad,
        origin[1] - 3.0,
        origin[2].min(origin[2] + fz * range) - pad,
    ];
    let max = [
        origin[0].max(origin[0] + fx * range) + pad,
        origin[1] + 3.0,
        origin[2].max(origin[2] + fz * range) + pad,
    ];
    let mut found = Vec::new();
    for id in game.native_entities_in(dimension, min, max) {
        if !kind_is_target(game, id) {
            continue;
        }
        let Some(reference) = game.native_entity(id) else {
            continue;
        };
        let Some(pos) = game.native_entity_position(reference) else {
            continue;
        };
        let dx = pos[0] - origin[0];
        let dz = pos[2] - origin[2];
        let along = dx * fx + dz * fz;
        if along < -width || along > range {
            continue;
        }
        let side_x = dx - fx * along.max(0.0);
        let side_z = dz - fz * along.max(0.0);
        if side_x * side_x + side_z * side_z > width * width + 0.25 {
            continue;
        }
        found.push((id, pos));
    }
    nearest_first(&mut found, origin, limit);
    found
}

/// Everything inside a box, nearest first.
fn targets_in(
    game: &mut super::Game<'_>,
    dimension: &str,
    min: [f64; 3],
    max: [f64; 3],
    limit: usize,
    origin: [f64; 3],
) -> Vec<(u32, [f64; 3])> {
    let mut found = Vec::new();
    for id in game.native_entities_in(dimension, min, max) {
        if !kind_is_target(game, id) {
            continue;
        }
        let Some(reference) = game.native_entity(id) else {
            continue;
        };
        let Some(pos) = game.native_entity_position(reference) else {
            continue;
        };
        if pos[0] < min[0] || pos[0] > max[0] || pos[1] < min[1] || pos[1] > max[1] {
            continue;
        }
        if pos[2] < min[2] || pos[2] > max[2] {
            continue;
        }
        found.push((id, pos));
    }
    nearest_first(&mut found, origin, limit);
    found
}

fn sphere(origin: [f64; 3], radius: f64) -> ([f64; 3], [f64; 3]) {
    (
        [origin[0] - radius, origin[1] - radius, origin[2] - radius],
        [origin[0] + radius, origin[1] + radius, origin[2] + radius],
    )
}

/// The pack's knockback: a horizontal push of `strength` plus a small lift.
fn push_away(game: &mut super::Game<'_>, id: u32, from: [f64; 3], strength: f64) {
    let Some(reference) = game.native_entity(id) else {
        return;
    };
    let Some(pos) = game.native_entity_position(reference) else {
        return;
    };
    let dx = pos[0] - from[0];
    let dz = pos[2] - from[2];
    let len = (dx * dx + dz * dz).sqrt().max(0.001);
    let _ = game.native_entity_set_velocity(
        reference,
        [dx / len * strength, strength * 0.3, dz / len * strength],
    );
}

fn hurt(
    game: &mut super::Game<'_>,
    dimension: &str,
    id: u32,
    amount: f32,
    damage: &str,
    by: u32,
) -> bool {
    game.native_hurt_entity(dimension, id, amount, damage, Some(by))
}

fn heal(game: &mut super::Game<'_>, player: &NativeServerPlayer, amount: f32) -> bool {
    let target = (player.health + amount).min(20.0);
    game.native_set_player_status(player.uuid, Some(target), None, None)
}

fn plain_stack(item: &str, count: u32) -> ItemStack {
    ItemStack {
        item: Arc::from(item),
        count,
        damage: 0,
        extra: None,
    }
}

fn block_at(game: &mut super::Game<'_>, pos: [f64; 3]) -> String {
    game.native_block([
        pos[0].floor() as i32,
        pos[1].floor() as i32,
        pos[2].floor() as i32,
    ])
}

fn free_block(game: &mut super::Game<'_>, pos: [f64; 3]) -> bool {
    let block = block_at(game, pos);
    block.contains("air") || block.contains("water") || block.contains("grass")
}

fn in_water(game: &mut super::Game<'_>, player: &NativeServerPlayer) -> bool {
    block_at(game, player.position).contains("water")
}

fn spawn_opts(name: Option<&str>) -> super::native_mobs::NativeSpawn {
    super::native_mobs::NativeSpawn {
        name: name.map(|n| n.to_string()),
        health: None,
        no_ai: false,
        invisible: false,
        silent: false,
        invulnerable: false,
        no_gravity: false,
    }
}

/// The acting player's entity id, for damage attribution.
fn entity_id(player: &NativeServerPlayer) -> u32 {
    u32::try_from(player.entity_id).unwrap_or(0)
}

fn no_target(skill: PackSkill) -> String {
    format!(
        "[愚者 Rust] 半径 {} 格内没有有效目标（no_target）；未触发共享冷却。",
        skill.spec().radius
    )
}

fn spud_creatures<'g>(
    game: &'g super::Game<'_>,
) -> impl Iterator<Item = (u32, SpudLease)> + 'g {
    use super::commands::Target;
    game.mobs
        .iter()
        .filter(|mob| mob.alive() && !mob.removed)
        .filter_map(move |mob| {
            game.tags_of(Target::Mob(mob.id))
                .iter()
                .find_map(|tag| SpudLease::from_tag(tag))
                .map(|lease| (mob.id, lease))
        })
}

pub(super) fn level_tick(game: &mut super::Game<'_>, dimension: &str) {
    if game.level_pass.running != Some(true) {
        return;
    }
    let Ok(now) = u64::try_from(game.world.game_time) else {
        return;
    };
    let expired: Vec<_> = spud_creatures(game)
        .filter(|(_, lease)| lease.expired(now))
        .map(|(id, _)| id)
        .collect();
    for id in expired {
        game.native_remove_mob(dimension, id);
    }

    let Some(world_dir) = game.native_world_dir() else {
        return;
    };
    let (spud_due, wing_due) = {
        let Ok(mut states) = players().try_lock() else {
            return;
        };
        let mut spud_due = Vec::new();
        let mut wing_due = Vec::new();
        for ((dir, owner), slot) in states.iter_mut() {
            if *dir != world_dir {
                continue;
            }
            if slot.spud_blast.as_ref().is_some_and(|(level, at)| {
                level == dimension && (now >= *at || now < slot.last_tick)
            }) {
                slot.spud_blast = None;
                if slot.form == Some(Form::MiniSpud) && now >= slot.last_tick {
                    spud_due.push(*owner);
                }
            }
            if let Some(action) = slot.wing_action.as_ref().filter(|a| a.dimension == dimension) {
                let frame = now.checked_sub(action.cast_at);
                let due = match (action.kind, frame) {
                    (WingImpulse::Burst, Some(WingImpulse::FRAME)) => Some(WingImpulse::Burst),
                    (WingImpulse::Dive, Some(DIVE_HIT_FRAME)) => Some(WingImpulse::Dive),
                    _ => None,
                };
                if let Some(kind) = due {
                    wing_due.push((*owner, action.entity_id, kind, slot.minion));
                }
                let last = match action.kind {
                    WingImpulse::Burst => WingImpulse::FRAME,
                    WingImpulse::Dive => DIVE_HIT_FRAME,
                };
                if frame.is_none_or(|age| age >= last) {
                    slot.wing_action = None;
                }
            }
        }
        (spud_due, wing_due)
    };
    if spud_due.is_empty() && wing_due.is_empty() {
        return;
    }
    for player in game.native_server_players() {
        if player.dimension != dimension || player.health <= 0.0 || player.game_mode == 3 {
            continue;
        }
        if spud_due.contains(&player.uuid) {
            let hits = spud_blast(game, &player, dimension);
            game.native_tell(
                player.uuid,
                Text::literal(format!("[愚者 Rust] 毒薯惊喜：安全冲击命中 {hits} 个目标。")),
            );
        }
        if let Some(&(_, _, kind, minion)) = wing_due.iter().find(|(owner, id, _, _)| {
            *owner == player.uuid && *id == player.entity_id
        }) {
            resolve_wing_action(game, &player, dimension, kind, minion);
        }
    }
}

fn resolve_wing_action(
    game: &mut super::Game<'_>,
    player: &NativeServerPlayer,
    dimension: &str,
    kind: WingImpulse,
    minion: Option<u32>,
) {
    let [x, y, z] = player.position;
    let (at, spread, speed, count) = match kind {
        WingImpulse::Burst => ([x, y + 0.7, z], [0.55, 0.35, 0.55], 0.03, 16),
        WingImpulse::Dive => ([x, y + 0.4, z], [0.75, 0.35, 0.75], 0.05, 20),
    };
    game.native_send_particles_in_place(
        &ParticleOptions::simple(ParticleType::DragonBreath), None, at, spread, speed, count,
    );
    if kind == WingImpulse::Burst {
        game.native_play_sound_in_place("minecraft:entity.ender_dragon.flap", player.position, 7, 0.9, 1.15);
        return;
    }
    let hit = wing_dive_hit(game, player, dimension, minion);
    let message = if hit {
        "[愚者 Rust] 龙翼俯冲命中 1 个目标。"
    } else {
        "[愚者 Rust] 龙翼俯冲未命中。"
    };
    game.native_tell(player.uuid, Text::literal(message));
}

fn wing_dive_hit(game: &mut super::Game<'_>, player: &NativeServerPlayer, dimension: &str, minion: Option<u32>) -> bool {
    use super::commands::Target;
    let spec = PackSkill::DragonWingDive.spec();
    let eyes = eye(player);
    let look = look_vector(player.yaw, player.pitch);
    let height = if player.gliding || player.eye_height < 0.5 { 0.6 } else { 1.8 };
    let team = game.score.board.players_team(&player.name);
    let nearest = game.mobs.iter().filter(|mob| {
        if !mob.alive() || mob.removed || mob.extra.tame || minion == Some(mob.id)
            || team.zip(game.mob_team(mob.id)).is_some_and(|(a, b)| std::ptr::eq(a, b))
        {
            return false;
        }
        let bounds = mob.bounds();
        let lo = bounds.min_position();
        let hi = bounds.max_position();
        in_dive_sweep(player.position, height, eyes, look, [[lo.x, lo.y, lo.z], [hi.x, hi.y, hi.z]], spec.radius, spec.width)
            && !game.tags_of(Target::Mob(mob.id)).iter().filter_map(|tag| SpudLease::from_tag(tag)).any(|lease| lease.owner == player.uuid)
    }).map(|mob| {
        (mob.id, distance2(player.position, [mob.position.x, mob.position.y, mob.position.z]))
    }).min_by(|a, b| a.1.total_cmp(&b.1).then_with(|| a.0.cmp(&b.0)));

    let Some((id, _)) = nearest else { return false; };
    if !hurt(game, dimension, id, spec.damage, ATTACK, entity_id(player)) {
        return false;
    }
    if let Some(mob) = game.mobs.iter_mut().find(|mob| mob.id == id && !mob.removed) {
        mob.knockback(spec.knockback, player.position[0] - mob.position.x,
            player.position[2] - mob.position.z, &Damage::player(player.position));
    }
    true
}

fn spud_blast(game: &mut super::Game<'_>, player: &NativeServerPlayer, dimension: &str) -> usize {
    let spec = PackSkill::MiniSpudPoisonousSurprise.spec();
    let [x, y, z] = player.position;
    let origin = [x, y + 0.8, z];
    let (min, max) = sphere(origin, spec.radius);
    let found = targets_in(game, dimension, min, max, usize::MAX, player.position);
    let allowed: Vec<_> = found
        .into_iter()
        .filter(|(id, _)| {
            game.mobs.iter().any(|mob| {
                mob.id == *id && mob.alive() && !mob.removed && !mob.extra.tame
            }) && !game
                .score
                .board
                .players_team(&player.name)
                .zip(game.mob_team(*id))
                .is_some_and(|(a, b)| std::ptr::eq(a, b))
        })
        .take(spec.max_targets)
        .collect();
    let mut hits = 0;
    for (id, at) in allowed {
        if hurt(game, dimension, id, spec.damage, ATTACK, entity_id(player)) {
            hits += 1;
            push_away(game, id, at, spec.knockback);
        }
    }
    hits
}

fn random_index(game: &mut super::Game<'_>, len: usize) -> usize {
    game.world.random.next_int_bound(len as i32).unwrap_or(0) as usize
}

fn poisonous_surprise(
    game: &mut super::Game<'_>,
    slot: &mut Slot,
    player: &NativeServerPlayer,
    dimension: &str,
    now: u64,
) -> Result<String, String> {
    const POTATO: &str = "minecraft:poisonous_potato";
    let mut owner_count = 0;
    let mut level_count = 0;
    for (_, lease) in spud_creatures(game).filter(|(_, lease)| !lease.expired(now)) {
        owner_count += usize::from(lease.owner == player.uuid);
        level_count += 1;
    }
    if owner_count >= SPUD_OWNER_CAP || level_count >= SPUD_LEVEL_CAP {
        return Err("[愚者 Rust] 临时生物数量已达上限。".into());
    }
    if game.native_count_items(POTATO) == 0 {
        return Err("[愚者 Rust] 背包中没有毒马铃薯（no_poisonous_potato）。".into());
    }
    let Some(lease) = SpudLease::start(player.uuid, now) else {
        return Err("[愚者 Rust] 无法设置毒薯惊喜的到期时间。".into());
    };
    let consume = player.game_mode != 1;
    if consume && game.native_take_items(POTATO, 1) != 1 {
        return Err("[愚者 Rust] 毒马铃薯没有被扣除，技能未生效。".into());
    }

    let [x, y, z] = player.position;
    match SpudOutcome::from_roll(random_index(game, 100) as i32) {
        SpudOutcome::Resource => {
            let item = SPUD_RESOURCES[random_index(game, SPUD_RESOURCES.len())];
            // Horizon expires normal drops at 6000 age. Start this drop at
            // 5700 to use its built-in physics, pick-up delay and expiration.
            game.spawn_item_aged(
                plain_stack(item, SPUD_REWARD_COUNT),
                [x, y + 0.75, z],
                6000 - SPUD_LIFETIME as i32,
            );
            Ok(format!("[愚者 Rust] 毒薯惊喜：掉落 {item} × {SPUD_REWARD_COUNT}。"))
        }
        SpudOutcome::Explosion => {
            slot.spud_blast = Some((dimension.to_owned(), now + SPUD_EXPLOSION_DELAY));
            Ok("[愚者 Rust] 毒薯惊喜：即将触发安全冲击。".into())
        }
        SpudOutcome::Creature => {
            let kind = SPUD_CREATURES[random_index(game, SPUD_CREATURES.len())];
            let (fx, fz) = facing(player.yaw);
            let horizontal = f64::from(player.pitch).to_radians().cos() * 2.0;
            let spawn = [[x + fx * horizontal, y + 0.25, z + fz * horizontal], [x, y + 1.0, z]]
                .into_iter()
                .find(|at| {
                    let head = [at[0], at[1] + 1.0, at[2]];
                    [*at, head].into_iter().all(|p| {
                        game.native_block_collision(p.map(|v| v.floor() as i32)).is_empty()
                    })
                });
            let spawned = spawn.and_then(|at| {
                game.native_spawn_mob(dimension, kind, at, &spawn_opts(Some("毒薯惊喜")))
            });
            if let Some(id) = spawned {
                if game.native_entity(id).is_some_and(|entity| game.native_entity_add_tag(entity, &lease.tag())) {
                    return Ok(format!("[愚者 Rust] 毒薯惊喜：召来 {kind}，将在 15 秒后消失。"));
                }
                game.native_remove_mob(dimension, id);
            }
            if consume {
                if let Some(leftover) = game.native_give_stack(player.uuid, plain_stack(POTATO, 1)) {
                    game.spawn_item_own(leftover, [x, y + 0.75, z], 10);
                }
            }
            Err("[愚者 Rust] 临时生物没能生成，本次未消耗毒马铃薯或共享冷却。".into())
        }
    }
}

/// Runs one skill.
///
/// `Ok(reply)` means the world really changed (the shared cooldown is set);
/// `Err(reply)` means the cast was refused before touching anything.
fn cast(
    game: &mut super::Game<'_>,
    slot: &mut Slot,
    player: &NativeServerPlayer,
    dimension: &str,
    skill: PackSkill,
    now_tick: u64,
) -> Result<String, String> {
    let spec = skill.spec();
    let me = eye(player);
    let (fx, fz) = facing(player.yaw);
    let caster = entity_id(player);
    let mut hits = 0usize;
    let mut note = String::new();

    match skill {
        PackSkill::WitheriteHeadAssault => {
            let found = targets_ahead(game, dimension, me, player.yaw, spec.radius, spec.width, 1);
            let Some((_, at)) = found.first().copied() else {
                return Err(no_target(skill));
            };
            // A skull the pack calls a head lives 300 ticks; Horizon tracks it as
            // a projectile, not a mob, so `native_entity` never sees it back and
            // the cap has to run on the clock instead.
            slot.heads.retain(|(_, until)| *until > now_tick);
            if slot.heads.len() >= spec.max_targets {
                return Err(format!(
                    "[愚者 Rust] 受管凋零灵之首已达上限 {}（head_capacity_reached），本次未召唤。",
                    spec.max_targets
                ));
            }
            let from = [me[0] + fx * 0.75, me[1] - 0.1, me[2] + fz * 0.75];
            // The pack's own head is `boss_companions:witheriteshead`, which a
            // content-only Horizon does not have, so a plain wither skull stands
            // in and the reply says so. A skull is a projectile, not a mob, so it
            // comes in through `native_summon` (`/summon`) rather than the mob
            // spawner.
            let Some(head) = game.native_summon(
                dimension,
                "minecraft:wither_skull",
                from,
                horizon_client::mod_api::Compound::new(),
            ) else {
                return Err("[愚者 Rust] 无法生成凋零灵之首，本次未消耗共享冷却。".to_string());
            };
            if let Some(reference) = game.native_entity(head) {
                let dx = at[0] - from[0];
                let dy = at[1] - from[1];
                let dz = at[2] - from[2];
                let len = (dx * dx + dy * dy + dz * dz).sqrt().max(0.001);
                let _ = game.native_entity_set_velocity(
                    reference,
                    [dx / len * 0.9, dy / len * 0.9, dz / len * 0.9],
                );
            }
            slot.heads.push((head, now_tick + 300));
            hits = 1;
            note = format!(
                "召出 1 枚凋零灵之首（原包实体在 Horizon 里没有，改用原版凋零首），受管 {} 枚",
                slot.heads.len()
            );
        }
        PackSkill::WitheriteHeavyStrike => {
            let found = targets_ahead(
                game,
                dimension,
                me,
                player.yaw,
                spec.radius,
                spec.width,
                spec.max_targets,
            );
            for (id, at) in found {
                if hurt(game, dimension, id, spec.damage, ATTACK, caster) {
                    hits += 1;
                }
                push_away(game, id, at, spec.knockback);
            }
            if hits == 0 {
                return Err(no_target(skill));
            }
        }
        PackSkill::WarlingHeavyPunch => {
            let found = targets_ahead(
                game,
                dimension,
                me,
                player.yaw,
                spec.radius,
                spec.width,
                spec.max_targets,
            );
            let Some((id, at)) = found.first().copied() else {
                return Err(no_target(skill));
            };
            if hurt(game, dimension, id, spec.damage, ATTACK, caster) {
                hits = 1;
            }
            push_away(game, id, at, spec.knockback);
        }
        PackSkill::WarlingEchoShockwave => {
            let found = targets_ahead(
                game,
                dimension,
                me,
                player.yaw,
                spec.radius,
                spec.width,
                spec.max_targets,
            );
            for (id, at) in found {
                if hurt(game, dimension, id, spec.damage, ATTACK, caster) {
                    hits += 1;
                }
                push_away(game, id, at, spec.knockback);
            }
            if hits == 0 {
                return Err(no_target(skill));
            }
        }
        PackSkill::GuardiansHatchlingArrow => {
            let from = [me[0] + fx * 0.6, me[1] - 0.1, me[2] + fz * 0.6];
            let Some(arrow) = game.native_summon(
                dimension,
                "minecraft:arrow",
                from,
                horizon_client::mod_api::Compound::new(),
            ) else {
                return Err("[愚者 Rust] 无法生成箭矢实体，本次未消耗共享冷却。".to_string());
            };
            if let Some(reference) = game.native_entity(arrow) {
                // The pack calls Arrow.shoot with velocity 1.6 and inaccuracy 12.
                let _ = game.native_entity_set_velocity(reference, [fx * 1.6, 0.05, fz * 1.6]);
            }
            hits = 1;
            note = "射出一支守望箭（原版箭矢，伤害取原版）".to_string();
        }
        PackSkill::GuardiansHatchlingTidalBlessing => {
            let effects = [
                NativeEffect {
                    id: "minecraft:water_breathing".to_string(),
                    amplifier: 0,
                    duration: 300,
                    ambient: false,
                    particles: true,
                },
                NativeEffect {
                    id: "minecraft:dolphins_grace".to_string(),
                    amplifier: 0,
                    duration: 300,
                    ambient: false,
                    particles: true,
                },
            ];
            for effect in effects {
                if game.native_add_effect(player.uuid, &effect) {
                    hits += 1;
                }
            }
            if hits == 0 {
                return Err("[愚者 Rust] 水下呼吸/海豚的恩惠都没能加上。".to_string());
            }
            note = "获得 15 秒（300 tick）水下呼吸与海豚的恩惠".to_string();
        }
        PackSkill::GuardiansHatchlingTidalDash => {
            if !in_water(game, player) {
                return Err("[愚者 Rust] 该技能只能在水中使用（requires_water）。".to_string());
            }
            let to = [
                player.position[0] + fx * spec.radius,
                player.position[1],
                player.position[2] + fz * spec.radius,
            ];
            if !game.native_teleport_player(player.uuid, dimension, to, player.yaw, player.pitch) {
                return Err("[愚者 Rust] 潮涌突进没能移动玩家，本次未消耗共享冷却。".to_string());
            }
            let found = targets_ahead(
                game,
                dimension,
                to,
                player.yaw,
                spec.radius,
                spec.width,
                spec.max_targets,
            );
            for (id, at) in found {
                if hurt(game, dimension, id, spec.damage, ATTACK, caster) {
                    hits += 1;
                }
                push_away(game, id, at, spec.knockback);
            }
            // The dash always moves; the hit is only what happened to be in the
            // way, as in the pack (an empty path still dashes).
            if hits == 0 {
                hits = 1;
                note = format!("潮涌突进 {} 格（路径上没有敌人）", spec.radius as i32);
            } else {
                note = format!("潮涌突进 {} 格，撞到 {} 个目标", spec.radius as i32, hits);
            }
        }
        PackSkill::DragonWingEndurance => {
            // Unlike burst/dive, the original endurance cast allows standing
            // on the ground. Its effect only contributes motion while gliding.
            super::yuzhe_flight::grant(game, player.uuid)?;
            hits = 1;
            note = "龙翼耐力：稍后获得 15 秒持续滑翔助推（需双方使用此 Rust 构建，不授予创造飞行）"
                .to_string();
        }
        PackSkill::DragonWingBurst | PackSkill::DragonWingDive => {
            if !player.gliding {
                return Err(
                    "[愚者 Rust] 该技能需要正在使用鞘翅飞行（requires_elytra_flight）。".to_string(),
                );
            }
            let (kind, label) = if skill == PackSkill::DragonWingBurst {
                (WingImpulse::Burst, "龙翼爆发")
            } else {
                (WingImpulse::Dive, "龙翼俯冲")
            };
            super::yuzhe_flight::grant_impulse(game, player.uuid, kind)?;
            slot.wing_action = Some(WingAction {
                kind, dimension: dimension.to_owned(), cast_at: now_tick, entity_id: player.entity_id,
            });
            return Ok(format!("[愚者 Rust] 已施放{label}。共享冷却 60 tick。"));
        }
        PackSkill::MiniSpudPoisonousSurprise => {
            return poisonous_surprise(game, slot, player, dimension, now_tick);
        }
        PackSkill::MiniSpudHealingBiscuit => {
            if player.health >= 20.0 {
                return Err("[愚者 Rust] 生命值已经全满（already_full_health）。".to_string());
            }
            // The pack eats its own `boss_companions:healing_biscuit`, absent
            // from a content-only Horizon, so the heal is real but the item cost
            // cannot be charged. Said plainly in the reply.
            if !heal(game, player, 3.0) {
                return Err("[愚者 Rust] 恢复生命值失败，本次未消耗共享冷却。".to_string());
            }
            hits = 1;
            note = "恢复最大生命值的 15%（3 点）；原包的治愈饼干在 Horizon 里没有对应物品，未扣物品"
                .to_string();
        }
        PackSkill::MirrorBladeCombo => {
            let found = targets_ahead(
                game,
                dimension,
                me,
                player.yaw,
                spec.radius,
                spec.width,
                spec.max_targets,
            );
            let Some((id, at)) = found.first().copied() else {
                return Err(no_target(skill));
            };
            if hurt(game, dimension, id, spec.damage, ATTACK, caster) {
                hits += 1;
            }
            push_away(game, id, at, spec.knockback);
            // 40 % of combos chain a second, different sword form.
            if now_tick % 5 < 2 && game.native_entity(id).is_some() {
                if hurt(game, dimension, id, spec.follow_up, ATTACK, caster) {
                    hits += 1;
                    note = "镜刃四式：衔接了第二种剑技".to_string();
                }
            }
        }
        PackSkill::ShadowSlash => {
            // In the pack this hands off to Iron's Spells, so its numbers live in
            // that mod; these are the stand-ins this port uses.
            let found = targets_ahead(
                game,
                dimension,
                me,
                player.yaw,
                spec.radius,
                spec.width,
                spec.max_targets,
            );
            for (id, at) in found {
                if hurt(game, dimension, id, spec.damage, ATTACK, caster) {
                    hits += 1;
                }
                push_away(game, id, at, spec.knockback);
            }
            if hits == 0 {
                return Err(no_target(skill));
            }
            note = "暗影斩击（原包委托 Iron's Spells 施法，数值为本移植自定）".to_string();
        }
        PackSkill::DoppelPortal => {
            let mut landed = None;
            let mut step = spec.radius;
            while step >= 2.0 {
                let to = [
                    player.position[0] + fx * step,
                    player.position[1],
                    player.position[2] + fz * step,
                ];
                if free_block(game, to) && free_block(game, [to[0], to[1] + 1.0, to[2]]) {
                    landed = Some((to, step));
                    break;
                }
                step -= 1.0;
            }
            let Some((to, step)) = landed else {
                return Err("[愚者 Rust] 前方没有安全落点，镜界跃迁取消。".to_string());
            };
            if !game.native_teleport_player(player.uuid, dimension, to, player.yaw, player.pitch) {
                return Err("[愚者 Rust] 镜界跃迁没能移动玩家，本次未消耗共享冷却。".to_string());
            }
            hits = 1;
            note = format!(
                "镜界跃迁：向前 {} 格（原包由 darkdoppelganger 的传送法术完成）",
                step as i32
            );
        }
        PackSkill::SummonDoppelMinion => {
            if let Some(id) = slot.minion {
                if game.native_entity(id).is_some() {
                    return Err(
                        "[愚者 Rust] 你已经拥有一名存活的镜影仆从（already_has_minion）。".to_string(),
                    );
                }
            }
            let at = [me[0] + fx * 2.0, player.position[1], me[2] + fz * 2.0];
            let Some(id) = game.native_spawn_mob(
                dimension,
                "minecraft:zombie",
                at,
                &spawn_opts(Some("镜影仆从")),
            ) else {
                return Err("[愚者 Rust] 镜影仆从没能生成，本次未消耗共享冷却。".to_string());
            };
            slot.minion = Some(id);
            hits = 1;
            note = "召唤镜影仆从（Horizon 生成表里没有玩家模型 NPC，用原版生物代其外形）".to_string();
        }
        PackSkill::LifeDrain => {
            let (min, max) = sphere(me, spec.radius);
            let found = targets_in(game, dimension, min, max, spec.max_targets, me);
            if found.is_empty() {
                return Err(no_target(skill));
            }
            for (id, _) in found {
                if hurt(game, dimension, id, spec.damage, ATTACK, caster) {
                    hits += 1;
                }
            }
            if hits > 0 {
                // The pack heals min(16.0, actual health lost); Horizon gives no
                // way to read a mob's health back, so this caps at hits * damage.
                let healed = (hits as f32 * spec.damage).min(16.0);
                let _ = heal(game, player, healed);
                note = format!("吸取 {hits} 个目标的生命（回血取 min(16, 实际损血) 的近似）");
            }
        }
    }

    if hits == 0 {
        return Err(no_target(skill));
    }
    let suffix = if note.is_empty() {
        String::new()
    } else {
        format!("；{note}")
    };
    Ok(format!(
        "[愚者 Rust] {}：命中/作用 {hits} 处{suffix}；共享冷却 {} tick。",
        skill.name(),
        yuzhe_crop_skills_engine::packs::SHARED_COOLDOWN_TICKS
    ))
}
