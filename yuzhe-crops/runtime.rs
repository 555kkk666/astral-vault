// Independent behaviour port of the Fool pack's crop-skill set. Written from
// the mod's own skill text; this module is inserted into
// crates/horizon-client/src/game.rs by horizon-mixins.
//
// Ten skills share one entry point. The three sowing skills use the engine's
// spherical sowing algorithm; the other seven use the engine's skill table,
// target order and food/cooldown gate, with the block and entity work done here
// through Horizon's authoritative host calls.
use std::collections::HashMap;
use std::path::PathBuf;
use std::sync::{Mutex, OnceLock};

use horizon_client::mod_api::{NativeCommand, NativeServerPlayer};
use horizon_client::text::Text;
use yuzhe_crop_skills_engine::skills::{self, Gate, Skill as Extra};
use yuzhe_crop_skills_engine::{
    Block, BlockPos, CastContext, Crop, PlayerState, Refusal, Skill, World,
};

const MOD_ID: &str = "yuzhe_crop_skills";
const ROOT: &str = "yuzhe_crop";
const ROOT_MORPH: &str = "yuzhe_morph";
const OP_LEVEL: u8 = 2;

/// The pack's crop-critter morphs. Each one owns the skills the original mod
/// registers for that critter entity, so a skill is only usable in its morph —
/// the gating the pack gets from the morph system, reproduced without it.
#[derive(Clone, Copy, Debug, Eq, PartialEq)]
enum Morph {
    Wheat,
    Carrot,
    Beetroot,
    Potato,
    PoisonousPotato,
    Pumpkin,
    Melon,
    Cocoa,
    NetherWart,
    Torchflower,
    Pitcher,
}

impl Morph {
    const ALL: [Morph; 11] = [
        Morph::Wheat,
        Morph::Carrot,
        Morph::Beetroot,
        Morph::Potato,
        Morph::PoisonousPotato,
        Morph::Pumpkin,
        Morph::Melon,
        Morph::Cocoa,
        Morph::NetherWart,
        Morph::Torchflower,
        Morph::Pitcher,
    ];

    /// The short command word.
    fn word(self) -> &'static str {
        match self {
            Morph::Wheat => "wheat",
            Morph::Carrot => "carrot",
            Morph::Beetroot => "beetroot",
            Morph::Potato => "potato",
            Morph::PoisonousPotato => "poisonous_potato",
            Morph::Pumpkin => "pumpkin",
            Morph::Melon => "melon",
            Morph::Cocoa => "cocoa",
            Morph::NetherWart => "nether_wart",
            Morph::Torchflower => "torchflower",
            Morph::Pitcher => "pitcher",
        }
    }

    /// The entity the pack's morph is keyed on (`cropcritters:<name>_critter`).
    fn id(self) -> &'static str {
        match self {
            Morph::Wheat => "cropcritters:wheat_critter",
            Morph::Carrot => "cropcritters:carrot_critter",
            Morph::Beetroot => "cropcritters:beetroot_critter",
            Morph::Potato => "cropcritters:potato_critter",
            Morph::PoisonousPotato => "cropcritters:poisonous_potato_critter",
            Morph::Pumpkin => "cropcritters:pumpkin_critter",
            Morph::Melon => "cropcritters:melon_critter",
            Morph::Cocoa => "cropcritters:cocoa_critter",
            Morph::NetherWart => "cropcritters:nether_wart_critter",
            Morph::Torchflower => "cropcritters:torchflower_critter",
            Morph::Pitcher => "cropcritters:pitcher_critter",
        }
    }

    fn label(self) -> &'static str {
        match self {
            Morph::Wheat => "小麦精灵",
            Morph::Carrot => "胡萝卜精灵",
            Morph::Beetroot => "甜菜根精灵",
            Morph::Potato => "马铃薯精灵",
            Morph::PoisonousPotato => "毒马铃薯精灵",
            Morph::Pumpkin => "南瓜精灵",
            Morph::Melon => "西瓜精灵",
            Morph::Cocoa => "可可豆精灵",
            Morph::NetherWart => "下界疣精灵",
            Morph::Torchflower => "火把花精灵",
            Morph::Pitcher => "猪笼草精灵",
        }
    }

    fn from_word(word: &str) -> Option<Morph> {
        let word = word.strip_suffix("_critter").unwrap_or(word);
        if word == "off" || word == "none" || word == "human" {
            return None;
        }
        Morph::ALL
            .into_iter()
            .find(|morph| morph.word() == word || morph.id() == word)
    }
}


/// One actor's cooldowns plus the last tick we saw for that actor.
///
/// `last_tick` exists only to notice a clock that went backwards (a world
/// reloaded from an earlier save): a cooldown stamped in the old epoch would
/// otherwise lock the skill until the world caught up.
struct Slot {
    state: PlayerState,
    gate: Gate,
    last_tick: u64,
    /// The critter the actor is morphed as, if any. Persisted per player so a
    /// relogin keeps the form; cleared only by `/yuzhe_morph off`.
    morph: Option<Morph>,
}

type Players = HashMap<(PathBuf, u128), Slot>;
static PLAYERS: OnceLock<Mutex<Players>> = OnceLock::new();

fn players() -> &'static Mutex<Players> {
    PLAYERS.get_or_init(|| Mutex::new(HashMap::new()))
}

pub(crate) fn register(game: &mut super::Game<'_>, commands: &mut Vec<NativeCommand>) {
    if game.native_on(MOD_ID) {
        // Development entry points: the pack's own unlock flow (kill the
        // critter, then pick the identity in the morph screen) is NOT ported,
        // so `/yuzhe_morph` stands in for it and `/yuzhe_crop` still checks
        // that the current morph really owns the skill.
        commands.push(NativeCommand::op("yuzhe_morph <critter:word>", OP_LEVEL));
        commands.push(NativeCommand::op("yuzhe_crop <skill:word>", OP_LEVEL));
    }
    // The boss-companion and dark-doppelganger packs live in their own module
    // and register through it.
    super::yuzhe_forms::register(game, commands);
}

fn reply(game: &mut super::Game<'_>, message: impl Into<String>) {
    game.native_feedback(Text::literal(message.into()));
}

/// The skill a command word selects.
enum Chosen {
    Sow(Skill),
    Extra(Extra),
}

fn chosen(word: &str) -> Option<Chosen> {
    Some(match word {
        "wheat" | "sow_wheat" => Chosen::Sow(Skill::SowWheat),
        "potatoes" | "sow_potatoes" => Chosen::Sow(Skill::SowPotatoes),
        "pumpkins" | "sow_pumpkins" => Chosen::Sow(Skill::SowPumpkins),
        "carrots" | "cultivate_carrots" => Chosen::Extra(Extra::CultivateCarrots),
        "beetroots" | "nourish_beetroots" => Chosen::Extra(Extra::NourishBeetroots),
        "rain" | "growth_rain" => Chosen::Extra(Extra::GrowthRain),
        "harvest" | "harvest_and_replant" => Chosen::Extra(Extra::HarvestAndReplant),
        "wart" | "cultivate_nether_wart" => Chosen::Extra(Extra::CultivateNetherWart),
        "slam" | "giant_potato_slam" => Chosen::Extra(Extra::GiantPotatoSlam),
        "toxic" | "toxic_burst" => Chosen::Extra(Extra::ToxicBurst),
        "sunlit" | "sunlit_growth" => Chosen::Extra(Extra::SunlitGrowth),
        "vortex" | "devouring_vortex" => Chosen::Extra(Extra::DevouringVortex),
        _ => return None,
    })
}

impl Chosen {
    /// The morph the pack registers this skill under.
    fn needed_morph(&self) -> Morph {
        match self {
            Chosen::Sow(Skill::SowWheat) => Morph::Wheat,
            Chosen::Sow(Skill::SowPotatoes) => Morph::Potato,
            Chosen::Sow(Skill::SowPumpkins) => Morph::Pumpkin,
            Chosen::Extra(Extra::CultivateCarrots) => Morph::Carrot,
            Chosen::Extra(Extra::NourishBeetroots) => Morph::Beetroot,
            Chosen::Extra(Extra::GrowthRain) => Morph::Melon,
            Chosen::Extra(Extra::HarvestAndReplant) => Morph::Cocoa,
            Chosen::Extra(Extra::CultivateNetherWart) => Morph::NetherWart,
            Chosen::Extra(Extra::GiantPotatoSlam) => Morph::Potato,
            Chosen::Extra(Extra::ToxicBurst) => Morph::PoisonousPotato,
            Chosen::Extra(Extra::SunlitGrowth) => Morph::Torchflower,
            Chosen::Extra(Extra::DevouringVortex) => Morph::Pitcher,
        }
    }

    fn name(&self) -> &'static str {
        match self {
            Chosen::Sow(skill) => match skill {
                Skill::SowWheat => "sow_wheat",
                Skill::SowPotatoes => "sow_potatoes",
                Skill::SowPumpkins => "sow_pumpkins",
            },
            Chosen::Extra(skill) => skill.name(),
        }
    }
}

pub(crate) fn perform(
    game: &mut super::Game<'_>,
    player: &NativeServerPlayer,
    command: &str,
    ran: &mut bool,
) {
    if super::yuzhe_forms::perform(game, player, command, ran) {
        return;
    }
    if *ran || !game.native_on(MOD_ID) {
        return;
    }
    let mut words = command.split_whitespace();
    let root = words.next();
    if root != Some(ROOT) && root != Some(ROOT_MORPH) {
        return;
    }
    *ran = true;
    // The command tree is only rebuilt on refresh, so check the level again
    // here: everything below this line writes to the authoritative world.
    if player.permission < OP_LEVEL || player.game_mode == 3 || player.health <= 0.0 {
        reply(
            game,
            "[愚者 Rust] 仅允许存活、非旁观模式的管理员使用。变身只能由本命令临时指定，原包的解锁流程尚未移植。",
        );
        return;
    }
    let Some(world_dir) = game.native_world_dir() else {
        reply(game, "[愚者 Rust] 没有可用的权威世界。");
        return;
    };
    let Some(clock) = game.native_clock() else {
        reply(game, "[愚者 Rust] 无法读取世界 tick，未修改世界。");
        return;
    };
    let Ok(now_tick) = u64::try_from(clock.game_time) else {
        reply(game, "[愚者 Rust] 世界 tick 非法，未修改世界。");
        return;
    };
    let Ok(mut states) = players().try_lock() else {
        reply(game, "[愚者 Rust] 技能正在结算或状态锁不可用，本次未施放。");
        return;
    };
    let slot = states
        .entry((world_dir, player.uuid))
        .or_insert_with(|| Slot {
            state: PlayerState::default(),
            gate: Gate::default(),
            last_tick: now_tick,
            morph: None,
        });
    if now_tick < slot.last_tick {
        // The clock went backwards (world reloaded from an older save):
        // cooldowns from the old epoch must not survive it.
        slot.state = PlayerState::default();
        slot.gate = Gate::default();
    }
    slot.last_tick = now_tick;
    if root == Some(ROOT_MORPH) {
        match words.next() {
            Some("off") | Some("none") | Some("human") => {
                slot.morph = None;
                reply(game, "[愚者 Rust] 已解除变身。");
            }
            Some(word) => match Morph::from_word(word) {
                Some(morph) => {
                    slot.morph = Some(morph);
                    reply(
                        game,
                        format!(
                            "[愚者 Rust] 已变身为{}（{}）。这是开发入口，原包靠击杀精灵解锁形态。",
                            morph.label(),
                            morph.id()
                        ),
                    );
                }
                None => {
                    reply(
                        game,
                        format!("[愚者 Rust] 没有这种形态：{word}。可用：wheat carrot beetroot potato poisonous_potato pumpkin melon cocoa nether_wart torchflower pitcher off"),
                    );
                }
            },
            None => {
                let current = slot
                    .morph
                    .map(|morph| format!("{}（{}）", morph.label(), morph.id()))
                    .unwrap_or_else(|| "未变身".to_string());
                reply(
                    game,
                    format!(
                        "[愚者 Rust] 当前形态：{current}。用法：/yuzhe_morph wheat|carrot|beetroot|potato|poisonous_potato|pumpkin|melon|cocoa|nether_wart|torchflower|pitcher|off"
                    ),
                );
            }
        }
        return;
    }
    let Some(chosen) = words.next().and_then(chosen) else {
        reply(
            game,
            "[愚者 Rust] 用法：/yuzhe_crop wheat|potatoes|pumpkins|carrots|beetroots|rain|harvest|wart|slam|toxic|sunlit|vortex",
        );
        return;
    };
    let needed = chosen.needed_morph();
    if slot.morph != Some(needed) {
        let current = slot
            .morph
            .map(|morph| format!("{}（{}）", morph.label(), morph.id()))
            .unwrap_or_else(|| "未变身".to_string());
        reply(
            game,
            format!(
                "[愚者 Rust] {} 属于{}的形态，当前形态是{current}；未消耗饥饿值和冷却。",
                chosen.name(),
                needed.label()
            ),
        );
        return;
    }
    let Some(food_before) = game.native_player_food(player.uuid) else {
        reply(game, "[愚者 Rust] 无法读取当前玩家的饥饿值，未修改世界。");
        return;
    };
    if !(0..=20).contains(&food_before.0) || !food_before.1.is_finite() || !food_before.2.is_finite()
    {
        reply(game, "[愚者 Rust] 玩家饥饿状态非法，未修改世界。");
        return;
    }
    let dimension = player.dimension.to_string();
    match chosen {
        Chosen::Sow(skill) => sow(
            game,
            player,
            slot,
            skill,
            dimension,
            food_before,
            now_tick,
        ),
        Chosen::Extra(skill) => extra(
            game,
            player,
            slot,
            skill,
            dimension,
            food_before,
            now_tick,
        ),
    }
    drop(states);
}

/// The three sowing skills, unchanged from the first verified slice.
fn sow(
    game: &mut super::Game<'_>,
    player: &NativeServerPlayer,
    slot: &mut Slot,
    skill: Skill,
    dimension: String,
    food_before: (i32, f32, f32),
    now_tick: u64,
) {
    let ctx = CastContext {
        origin: player.position,
        food: food_before.0 as u8,
        now_tick,
        authorised: true,
    };
    let mut world = Host {
        game,
        uuid: player.uuid,
        dimension,
        food_before,
        cost: 1,
        charged: false,
        payment_failed: false,
    };
    let result = slot.state.cast(skill, ctx, &mut world);
    let refund_failed = result.is_err() && !world.refund();
    let payment_failed = world.payment_failed;
    if refund_failed {
        reply(
            world.game,
            "[愚者 Rust] 错误：没有种植成功，但临时饥饿扣款未能退回。请检查日志/玩家状态。",
        );
        return;
    }
    if payment_failed {
        reply(world.game, "[愚者 Rust] 无法扣除饥饿值，未种植，也未进入冷却。");
        return;
    }
    match result {
        Ok(outcome) => reply(
            world.game,
            format!(
                "[愚者 Rust] {:?}：种植 {} 株；饥饿 -{}；冷却至 tick {}（40 tick）。",
                skill, outcome.planted, outcome.food_cost, outcome.ready_at
            ),
        ),
        Err(Refusal::CoolingDown { ready_at }) => reply(
            world.game,
            format!(
                "[愚者 Rust] 冷却中，还剩 {} tick。",
                ready_at.saturating_sub(now_tick)
            ),
        ),
        Err(Refusal::InsufficientFood) => {
            reply(world.game, "[愚者 Rust] 至少需要 1 点饥饿值。")
        }
        Err(Refusal::NoEligibleTargets) => reply(
            world.game,
            "[愚者 Rust] 半径 4 格内没有可种植的位置；未消耗饥饿值和冷却。",
        ),
        Err(error) => reply(
            world.game,
            format!("[愚者 Rust] 施放被拒绝：{error:?}；未修改世界。"),
        ),
    }
}

/// The five farming and two combat skills.
fn extra(
    game: &mut super::Game<'_>,
    player: &NativeServerPlayer,
    slot: &mut Slot,
    skill: Extra,
    dimension: String,
    food_before: (i32, f32, f32),
    now_tick: u64,
) {
    let spec = skill.spec();
    let ready_at = match slot.gate.begin(skill, now_tick, food_before.0 as u8) {
        Ok(ready_at) => ready_at,
        Err(Refusal::CoolingDown { ready_at }) => {
            let left = ready_at.saturating_sub(now_tick);
            reply(
                game,
                format!("[愚者 Rust] 冷却中，还剩 {left} tick。"),
            );
            return;
        }
        Err(Refusal::InsufficientFood) => {
            reply(
                game,
                format!("[愚者 Rust] 至少需要 {} 点饥饿值。", spec.food),
            );
            return;
        }
        Err(error) => {
            reply(
                game,
                format!("[愚者 Rust] 施放被拒绝：{error:?}；未修改世界。"),
            );
            return;
        }
    };
    let Some(cells) = skills::targets(player.position, spec.radius) else {
        reply(game, "[愚者 Rust] 玩家位置非法，未修改世界。");
        return;
    };
    let mut host = Host {
        game,
        uuid: player.uuid,
        dimension,
        food_before,
        cost: spec.food,
        charged: false,
        payment_failed: false,
    };
    let done = if skill == Extra::ToxicBurst {
        host.toxic_burst(player)
    } else if skill.is_combat() {
        host.attack(skill, player, &cells, spec.radius)
    } else {
        host.farm(skill, &cells, spec.max_targets)
    };
    if done == 0 {
        // Nothing happened: give back anything a partial try already spent and
        // leave the cooldown untouched.
        if !host.refund() {
            reply(
                host.game,
                "[愚者 Rust] 错误：本次未生效，但临时饥饿扣款未能退回。",
            );
        } else if host.payment_failed {
            reply(host.game, "[愚者 Rust] 无法扣除饥饿值，本次未生效。");
        } else {
            reply(
                host.game,
                format!(
                    "[愚者 Rust] {}：半径 {} 格内没有可作用的目标；未消耗饥饿值和冷却。",
                    skill.name(),
                    spec.radius
                ),
            );
        }
        return;
    }
    if host.payment_failed {
        reply(
            host.game,
            "[愚者 Rust] 无法扣除饥饿值，本次改动未计入冷却。",
        );
        return;
    }
    slot.gate.commit(skill, ready_at);
    let verb = if skill.is_combat() { "命中" } else { "作用" };
    reply(
        host.game,
        format!(
            "[愚者 Rust] {}：{} {} 处；饥饿 -{}；冷却至 tick {}（{} tick）。",
            skill.name(),
            verb,
            done,
            spec.food,
            ready_at,
            spec.cooldown_ticks
        ),
    );
}

/// Authoritative host access for one cast: debits food once, before the first
/// world write, and can give the exact original food data back.
struct Host<'a, 'w> {
    game: &'a mut super::Game<'w>,
    uuid: u128,
    dimension: String,
    food_before: (i32, f32, f32),
    cost: u8,
    charged: bool,
    payment_failed: bool,
}

impl Host<'_, '_> {
    fn name(&self, pos: BlockPos) -> String {
        self.game.native_block(pos)
    }

    fn age(&self, pos: BlockPos) -> Option<u8> {
        self.game
            .native_block_property(pos, "age")
            .and_then(|value| value.parse().ok())
    }

    /// Place `id` at `pos` at its default state (age 0), then set `age` if it
    /// differs, and read the block back.
    fn place(&mut self, pos: BlockPos, id: &str, age: Option<u8>) -> bool {
        let Some(state) = self.game.native_default_state(id) else {
            return false;
        };
        if !self.charge() {
            return false;
        }
        if !self.game.native_set_block(&self.dimension, pos, state, 3) || self.name(pos) != id {
            return false;
        }
        match age {
            Some(age) if age != 0 => self.game.native_set_block_property(pos, "age", &age.to_string()),
            _ => true,
        }
    }

    /// Change one property of the block at `pos`, keeping its other properties.
    fn set_property(&mut self, pos: BlockPos, key: &str, value: &str) -> bool {
        if !self.charge() {
            return false;
        }
        self.game.native_set_block_property(pos, key, value)
    }

    /// Advance a crop one age stage.
    fn set_age(&mut self, pos: BlockPos, age: u8) -> bool {
        self.set_property(pos, "age", &age.to_string())
            && self.age(pos) == Some(age)
    }

    /// Wet the farmland at `pos` to its maximum moisture.
    fn wet(&mut self, pos: BlockPos) -> bool {
        self.set_property(pos, "moisture", "7")
    }

    /// Break a block as the player, so its drops go to the player's inventory.
    fn harvest(&mut self, pos: BlockPos) -> bool {
        if !self.charge() {
            return false;
        }
        self.game.native_player_break_block(self.uuid, pos, true)
    }

    /// Debit the skill's cost exactly once, before the first world write.
    fn charge(&mut self) -> bool {
        if self.charged {
            return true;
        }
        if self.payment_failed {
            return false;
        }
        let cost = i32::from(self.cost);
        if self.food_before.0 < cost {
            self.payment_failed = true;
            return false;
        }
        let after = self.food_before.0 - cost;
        let food = (after, self.food_before.1.min(after as f32), self.food_before.2);
        if !self
            .game
            .native_set_player_status(self.uuid, None, Some(food), None)
        {
            self.payment_failed = true;
            return false;
        }
        self.charged = true;
        true
    }

    fn refund(&mut self) -> bool {
        if !self.charged {
            return true;
        }
        let refunded =
            self.game
                .native_set_player_status(self.uuid, None, Some(self.food_before), None);
        if refunded {
            self.charged = false;
        }
        refunded
    }

    fn farm(&mut self, skill: Extra, cells: &[skills::Target], cap: usize) -> usize {
        let mut done = 0;
        for target in cells {
            if done == cap {
                break;
            }
            let cell = target.cell;
            let below = [cell[0], cell[1] - 1, cell[2]];
            let here = self.name(cell);
            match skill {
                Extra::CultivateCarrots => {
                    if here == "minecraft:air" {
                        let soil = self.name(below);
                        let tilled = match soil.as_str() {
                            "minecraft:farmland" => true,
                            "minecraft:dirt" | "minecraft:grass_block" => {
                                self.place(below, "minecraft:farmland", None)
                            }
                            _ => false,
                        };
                        if tilled && self.place(cell, "minecraft:carrots", Some(0)) {
                            done += 1;
                        }
                    }
                }
                Extra::NourishBeetroots => {
                    if here == "minecraft:beetroots" {
                        if let Some(age) = self.age(cell) {
                            if age < 3 && self.set_age(cell, age + 1) {
                                done += 1;
                            }
                        }
                    } else if here == "minecraft:air"
                        && self.name(below) == "minecraft:farmland"
                        && self.place(cell, "minecraft:beetroots", Some(0))
                    {
                        done += 1;
                    }
                }
                Extra::GrowthRain => {
                    if here == "minecraft:farmland" {
                        if self.wet(cell) {
                            done += 1;
                        }
                    } else if let Some(max_age) = crop_max_age(&here) {
                        if let Some(age) = self.age(cell) {
                            if age < max_age && self.set_age(cell, age + 1) {
                                done += 1;
                            }
                        }
                    }
                }
                Extra::HarvestAndReplant => {
                    let Some(max_age) = harvestable_max_age(&here) else {
                        continue;
                    };
                    if self.age(cell) != Some(max_age) {
                        continue;
                    }
                    let soil = self.name(below);
                    let ok_soil = if here == "minecraft:nether_wart" {
                        soil == "minecraft:soul_sand"
                    } else {
                        soil == "minecraft:farmland"
                    };
                    if !ok_soil {
                        continue;
                    }
                    if !self.harvest(cell) {
                        continue;
                    }
                    // Replant the same crop so the field stays harvested-by-one.
                    let replanted = self.place(cell, &here, Some(0));
                    done += 1;
                    let _ = replanted;
                }
                Extra::CultivateNetherWart => {
                    if here == "minecraft:nether_wart" {
                        if let Some(age) = self.age(cell) {
                            if age < 3 && self.set_age(cell, age + 1) {
                                done += 1;
                            }
                        }
                    } else if here == "minecraft:air"
                        && self.name(below) == "minecraft:soul_sand"
                        && self.place(cell, "minecraft:nether_wart", Some(0))
                    {
                        done += 1;
                    }
                }
                Extra::SunlitGrowth => {
                    // Sunlight pushes each crop up to two stages, never past
                    // ripe: the original writes the stage, it does not grow in
                    // two separate ticks.
                    if let Some(max_age) = crop_max_age(&here) {
                        if let Some(age) = self.age(cell) {
                            let target = age.saturating_add(2).min(max_age);
                            if target > age && self.set_age(cell, target) {
                                done += 1;
                            }
                        }
                    }
                }
                Extra::GiantPotatoSlam | Extra::ToxicBurst | Extra::DevouringVortex => break,
            }
        }
        done
    }

    fn toxic_burst(&mut self, player: &NativeServerPlayer) -> usize {
        const POISON: &str = "minecraft:poison";
        if self.game.dim.id() != self.dimension || self.game.remote.is_some() {
            return 0;
        }
        let Ok(attacker) = u32::try_from(player.entity_id) else {
            return 0;
        };
        let origin = player.position;
        let radius = Extra::ToxicBurst.spec().radius;
        let ids = self.game.native_entities_in(
            &self.dimension,
            origin.map(|value| value - radius),
            origin.map(|value| value + radius),
        );
        let mut candidates = Vec::new();
        for id in ids {
            let Some(mob) = self.game.mobs.iter().find(|mob| mob.id == id) else {
                continue;
            };
            if !mob.alive() || mob.extra.tame {
                continue;
            }
            let position = [mob.position.x, mob.position.y, mob.position.z];
            let Some(entity) = self.game.native_entity(id) else {
                continue;
            };
            let Some(uuid) = self.game.native_entity_uuid(entity) else {
                continue;
            };
            if self
                .game
                .player_team()
                .zip(self.game.mob_team(id))
                .is_some_and(|(player_team, mob_team)| std::ptr::eq(player_team, mob_team))
            {
                continue;
            }
            candidates.push((id, uuid, position));
        }

        let mut hits = 0;
        for id in skills::toxic_targets(origin, candidates) {
            let Some(velocity) = self
                .game
                .mobs
                .iter()
                .find(|mob| mob.id == id)
                .filter(|mob| mob.alive())
                .map(|mob| mob.velocity)
            else {
                continue;
            };
            if !self.charge() {
                break;
            }
            let hurt = self.game.native_hurt_entity(
                &self.dimension,
                id,
                skills::TOXIC_DAMAGE,
                "minecraft:player_attack",
                Some(attacker),
            );
            let mut poisoned = false;
            if let Some(mob) = self.game.mobs.iter_mut().find(|mob| mob.id == id) {
                mob.velocity = velocity;
                if mob.alive() {
                    let poison = |mob: &horizon_client::mobs::Mob| {
                        mob.extra.effects.iter().find(|effect| effect.0 == POISON).copied()
                    };
                    let before = poison(mob);
                    mob.add_effect(
                        POISON,
                        skills::TOXIC_POISON_TICKS,
                        skills::TOXIC_POISON_AMPLIFIER,
                    );
                    poisoned = before != poison(mob);
                }
            }
            hits += usize::from(hurt || poisoned);
        }
        hits
    }

    fn attack(
        &mut self,
        skill: Extra,
        player: &NativeServerPlayer,
        cells: &[skills::Target],
        radius: f64,
    ) -> usize {
        let caster = player.entity_id;
        // The slam acts around the caster (the target list only
        // supplies that centre); the vortex acts in the block of space in front
        // of the player, so it derives its own box from the facing.
        let (centre, box_min, box_max, reach) = if skill == Extra::DevouringVortex {
            let yaw = f64::from(player.yaw).to_radians();
            let (fx, fz) = (-yaw.sin(), yaw.cos());
            let origin = player.position;
            let centre = [
                origin[0] + fx * 3.0,
                origin[1] + 1.0,
                origin[2] + fz * 3.0,
            ];
            (
                centre,
                [centre[0] - 3.0, origin[1] - 1.5, centre[2] - 3.0],
                [centre[0] + 3.0, origin[1] + 2.5, centre[2] + 3.0],
                3.0_f64,
            )
        } else {
            // Entities move, so the query box comes from a fixed cell centre.
            let Some(first) = cells.first() else {
                return 0;
            };
            let centre = [
                f64::from(first.cell[0]) + 0.5,
                f64::from(first.cell[1]) + 0.5,
                f64::from(first.cell[2]) + 0.5,
            ];
            (
                centre,
                [
                    centre[0] - radius,
                    centre[1] - radius,
                    centre[2] - radius,
                ],
                [
                    centre[0] + radius,
                    centre[1] + radius,
                    centre[2] + radius,
                ],
                radius,
            )
        };
        let ids = self.game.native_entities_in(&self.dimension, box_min, box_max);
        let (amount, damage_type) = match skill {
            Extra::GiantPotatoSlam => (8.0_f32, "minecraft:player_attack"),
            Extra::DevouringVortex => (6.0_f32, "minecraft:magic"),
            _ => return 0,
        };
        let cap = skill.spec().max_targets;
        let mut hits = 0;
        for id in ids {
            if hits == cap {
                break;
            }
            if i32::try_from(id).ok() == Some(caster) {
                continue;
            }
            let Some(entity) = self.game.native_entity(id) else {
                continue;
            };
            let Some(kind) = self.game.native_entity_kind(entity) else {
                continue;
            };
            // The vortex pulls in ordinary enemies only, never players.
            if kind.contains("player")
                || kind.contains("item")
                || kind.contains("experience_orb")
                || kind.contains("arrow")
            {
                continue;
            }
            // The slam leaves bosses standing, as the skill text says.
            if skill == Extra::GiantPotatoSlam
                && matches!(
                    kind.as_str(),
                    "minecraft:wither" | "minecraft:ender_dragon" | "minecraft:warden"
                )
            {
                continue;
            }
            let Some(position) = self.game.native_entity_position(entity) else {
                continue;
            };
            let dx = position[0] - centre[0];
            let dy = position[1] - centre[1];
            let dz = position[2] - centre[2];
            if dx * dx + dy * dy + dz * dz > reach * reach {
                continue;
            }
            if !self.charge() {
                break;
            }
            let attacker = u32::try_from(caster).ok();
            if self.game.native_hurt_entity(
                &self.dimension,
                id,
                amount,
                damage_type,
                attacker,
            ) {
                hits += 1;
            }
        }
        if skill == Extra::DevouringVortex && hits > 0 {
            // One health point per target actually hurt, at most four. The
            // host caps the result at the player's maximum health.
            let healed = (hits as f32).min(4.0);
            let target_health = player.health + healed;
            if !self.game.native_set_player_status(
                self.uuid,
                Some(target_health),
                None,
                None,
            ) {
                self.game.native_feedback(horizon_client::text::Text::literal(
                    "[愚者 Rust] 吞噬涡流未能回复生命（玩家状态写入被拒绝）。",
                ));
            }
        }
        hits
    }
}

/// The age a growth skill pushes toward, per crop.
fn crop_max_age(name: &str) -> Option<u8> {
    match name {
        "minecraft:wheat"
        | "minecraft:carrots"
        | "minecraft:potatoes"
        | "minecraft:pumpkin_stem"
        | "minecraft:melon_stem" => Some(7),
        "minecraft:beetroots" | "minecraft:nether_wart" => Some(3),
        _ => None,
    }
}

/// Crops the harvest skill breaks and replants, and the age that means ripe.
fn harvestable_max_age(name: &str) -> Option<u8> {
    match name {
        "minecraft:wheat" | "minecraft:carrots" | "minecraft:potatoes" => Some(7),
        "minecraft:beetroots" | "minecraft:nether_wart" => Some(3),
        _ => None,
    }
}

impl World for Host<'_, '_> {
    fn block(&self, pos: BlockPos) -> Block {
        match self.name(pos).as_str() {
            "minecraft:air" | "minecraft:cave_air" | "minecraft:void_air" => Block::Air,
            "minecraft:farmland" => Block::Farmland,
            _ => Block::Other,
        }
    }

    fn try_plant(&mut self, soil: BlockPos, crop: Crop) -> bool {
        if self.block(soil) != Block::Farmland {
            return false;
        }
        let Some(above) = soil[1].checked_add(1) else {
            return false;
        };
        let pos = [soil[0], above, soil[2]];
        if self.block(pos) != Block::Air {
            return false;
        }
        let id = match crop {
            Crop::Wheat => "minecraft:wheat",
            Crop::Potatoes => "minecraft:potatoes",
            // The skill plants seeds; a pumpkin stem is the planted state.
            Crop::Pumpkin => "minecraft:pumpkin_stem",
        };
        self.place(pos, id, Some(0))
    }
}
