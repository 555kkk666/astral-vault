//! Rules for the two morph packs that follow the crop-critter one:
//! `thefool_boss_companions_morph` and `thefool_dark_doppelganger_morph`.
//!
//! Both packs give every active skill ONE shared cooldown (the pack text says
//! "与其他变身主动技能共用 3 秒全局冷却"), and neither charges hunger, so the
//! gate here is a single `ready_at` per actor instead of one slot per skill.
//!
//! The numbers below come from the packs' own jar: the skill text in their
//! `zh_cn` language file, and the constants read out of the compiled classes.
//! Where a number exists only inside another mod's code (Iron's Spells' damage
//! for the doppelganger's mirrored spells) it is marked as such.

/// The shared cooldown both packs put on every active skill: 3 s at 20 TPS.
pub const SHARED_COOLDOWN_TICKS: u64 = 60;
pub const SPUD_LIFETIME: u64 = 300;
pub const SPUD_REWARD_COUNT: u32 = 15;
pub const SPUD_OWNER_CAP: usize = 6;
pub const SPUD_LEVEL_CAP: usize = 48;
pub const SPUD_EXPLOSION_DELAY: u64 = 4;

pub const SPUD_RESOURCES: [&str; 11] = [
    "minecraft:diamond",
    "minecraft:emerald",
    "minecraft:netherite_ingot",
    "minecraft:gold_ingot",
    "minecraft:iron_ingot",
    "minecraft:copper_ingot",
    "minecraft:lapis_lazuli",
    "minecraft:redstone",
    "minecraft:coal",
    "minecraft:quartz",
    "minecraft:amethyst_shard",
];

pub const SPUD_CREATURES: [&str; 16] = [
    "minecraft:cow",
    "minecraft:sheep",
    "minecraft:pig",
    "minecraft:chicken",
    "minecraft:rabbit",
    "minecraft:fox",
    "minecraft:mooshroom",
    "minecraft:goat",
    "minecraft:zombie",
    "minecraft:skeleton",
    "minecraft:spider",
    "minecraft:husk",
    "minecraft:drowned",
    "minecraft:stray",
    "minecraft:pillager",
    "minecraft:slime",
];

#[derive(Clone, Copy, Debug, Eq, PartialEq)]
pub enum SpudOutcome {
    Resource,
    Explosion,
    Creature,
}

impl SpudOutcome {
    pub fn from_roll(roll: i32) -> Self {
        match roll.rem_euclid(100) {
            0..=9 => Self::Resource,
            10..=14 => Self::Explosion,
            _ => Self::Creature,
        }
    }
}

#[derive(Clone, Copy, Debug, Eq, PartialEq)]
pub struct SpudLease {
    pub owner: u128,
    expires: u64,
}

impl SpudLease {
    const PREFIX: &'static str = "yuzhe:mini_spud:";

    pub fn start(owner: u128, now: u64) -> Option<Self> {
        Some(Self {
            owner,
            expires: now.checked_add(SPUD_LIFETIME)?,
        })
    }

    pub fn expired(self, now: u64) -> bool {
        now >= self.expires
    }

    pub fn tag(self) -> String {
        format!("{}{:032x}:{}", Self::PREFIX, self.owner, self.expires)
    }

    pub fn from_tag(tag: &str) -> Option<Self> {
        let (owner, expires) = tag.strip_prefix(Self::PREFIX)?.split_once(':')?;
        if owner.len() != 32 {
            return None;
        }
        Some(Self {
            owner: u128::from_str_radix(owner, 16).ok()?,
            expires: expires.parse().ok()?,
        })
    }
}

/// One active skill of either pack.
#[derive(Clone, Copy, Debug, Eq, PartialEq)]
pub enum PackSkill {
    WitheriteHeadAssault,
    WitheriteHeavyStrike,
    WarlingHeavyPunch,
    WarlingEchoShockwave,
    GuardiansHatchlingArrow,
    GuardiansHatchlingTidalBlessing,
    GuardiansHatchlingTidalDash,
    DragonWingEndurance,
    DragonWingBurst,
    DragonWingDive,
    MiniSpudPoisonousSurprise,
    MiniSpudHealingBiscuit,
    MirrorBladeCombo,
    ShadowSlash,
    DoppelPortal,
    SummonDoppelMinion,
    LifeDrain,
}

/// What a skill needs to decide anything: reach, how wide the cone is, how many
/// things it may touch, how hard it hits and how far it throws them.
///
/// The numbers come from the packs' bytecode (`javap -p -c -constants`, see
/// `hmod-port/morph-notes/boss-and-doppel-numbers.md`), not from guesswork.
#[derive(Clone, Copy, Debug, PartialEq)]
pub struct Spec {
    /// Forward reach, in blocks.
    pub radius: f64,
    /// Half-width of the forward capsule, in blocks.
    pub width: f64,
    pub max_targets: usize,
    /// The first hit's damage; 0 when the skill does not hit.
    pub damage: f32,
    /// A chained second hit (the blade combo's follow-up); 0 when none.
    pub follow_up: f32,
    /// Knockback strength the pack passes to `knockback`.
    pub knockback: f64,
}

impl Spec {
    pub const fn new(
        radius: f64,
        width: f64,
        max_targets: usize,
        damage: f32,
        follow_up: f32,
        knockback: f64,
    ) -> Self {
        Self {
            radius,
            width,
            max_targets,
            damage,
            follow_up,
            knockback,
        }
    }
}

impl PackSkill {
    pub const ALL: [PackSkill; 17] = [
        PackSkill::WitheriteHeadAssault,
        PackSkill::WitheriteHeavyStrike,
        PackSkill::WarlingHeavyPunch,
        PackSkill::WarlingEchoShockwave,
        PackSkill::GuardiansHatchlingArrow,
        PackSkill::GuardiansHatchlingTidalBlessing,
        PackSkill::GuardiansHatchlingTidalDash,
        PackSkill::DragonWingEndurance,
        PackSkill::DragonWingBurst,
        PackSkill::DragonWingDive,
        PackSkill::MiniSpudPoisonousSurprise,
        PackSkill::MiniSpudHealingBiscuit,
        PackSkill::MirrorBladeCombo,
        PackSkill::ShadowSlash,
        PackSkill::DoppelPortal,
        PackSkill::SummonDoppelMinion,
        PackSkill::LifeDrain,
    ];

    /// The id the pack registers, which is also the command word.
    pub fn name(self) -> &'static str {
        match self {
            PackSkill::WitheriteHeadAssault => "witherite_head_assault",
            PackSkill::WitheriteHeavyStrike => "witherite_heavy_strike",
            PackSkill::WarlingHeavyPunch => "warling_heavy_punch",
            PackSkill::WarlingEchoShockwave => "warling_echo_shockwave",
            PackSkill::GuardiansHatchlingArrow => "guardians_hatchling_arrow",
            PackSkill::GuardiansHatchlingTidalBlessing => "guardians_hatchling_tidal_blessing",
            PackSkill::GuardiansHatchlingTidalDash => "guardians_hatchling_tidal_dash",
            PackSkill::DragonWingEndurance => "dragon_wing_endurance",
            PackSkill::DragonWingBurst => "dragon_wing_burst",
            PackSkill::DragonWingDive => "dragon_wing_dive",
            PackSkill::MiniSpudPoisonousSurprise => "mini_spud_poisonous_surprise",
            PackSkill::MiniSpudHealingBiscuit => "mini_spud_healing_biscuit",
            PackSkill::MirrorBladeCombo => "mirror_blade_combo",
            PackSkill::ShadowSlash => "shadow_slash",
            PackSkill::DoppelPortal => "doppel_portal",
            PackSkill::SummonDoppelMinion => "summon_doppel_minion",
            PackSkill::LifeDrain => "life_drain",
        }
    }

    pub fn spec(self) -> Spec {
        match self {
            // Target search 16 forward / 3 wide; the summoned skull itself hits
            // for 4.0, and one owner may keep three of them alive.
            PackSkill::WitheriteHeadAssault => Spec::new(16.0, 3.0, 3, 0.0, 0.0, 0.0),
            // 6.0, 2.5 x 0.85, one target, knockback 0.45.
            PackSkill::WitheriteHeavyStrike => Spec::new(2.5, 0.85, 1, 6.0, 0.0, 0.45),
            // 15.0, 2.25 x 0.8, one target, knockback 1.5.
            PackSkill::WarlingHeavyPunch => Spec::new(2.25, 0.8, 1, 15.0, 0.0, 1.5),
            // 8.0, cone 5.0 x 2.0, up to eight targets, knockback 1.2.
            PackSkill::WarlingEchoShockwave => Spec::new(5.0, 2.0, 8, 8.0, 0.0, 1.2),
            // A vanilla arrow: the mod contributes no damage of its own.
            PackSkill::GuardiansHatchlingArrow => Spec::new(0.0, 0.0, 1, 0.0, 0.0, 0.0),
            PackSkill::GuardiansHatchlingTidalBlessing => Spec::new(0.0, 0.0, 1, 0.0, 0.0, 0.0),
            // 6.0, 2.75 x 1.0, one target, knockback 0.9, water only.
            PackSkill::GuardiansHatchlingTidalDash => Spec::new(2.75, 1.0, 1, 6.0, 0.0, 0.9),
            PackSkill::DragonWingEndurance => Spec::new(0.0, 0.0, 1, 0.0, 0.0, 0.0),
            PackSkill::DragonWingBurst => Spec::new(0.0, 0.0, 1, 0.0, 0.0, 0.0),
            // 8.0, 3.0 x 1.1, one target, knockback 1.2.
            PackSkill::DragonWingDive => Spec::new(3.0, 1.1, 1, 8.0, 0.0, 1.2),
            // The safe explosion: radius 4.0, up to 16 targets, 6.0, kb 0.8.
            PackSkill::MiniSpudPoisonousSurprise => Spec::new(4.0, 0.0, 16, 6.0, 0.0, 0.8),
            PackSkill::MiniSpudHealingBiscuit => Spec::new(0.0, 0.0, 1, 0.0, 0.0, 0.0),
            // 12.0 then a 40%-chance 8.0 follow-up, 4.0 x 1.0, knockback 0.4.
            PackSkill::MirrorBladeCombo => Spec::new(4.0, 1.0, 1, 12.0, 8.0, 0.4),
            // Delegated to Iron's Spells, so the numbers are our chosen stand-in.
            PackSkill::ShadowSlash => Spec::new(4.0, 1.0, 3, 8.0, 0.0, 0.3),
            PackSkill::DoppelPortal => Spec::new(8.0, 0.0, 1, 0.0, 0.0, 0.0),
            PackSkill::SummonDoppelMinion => Spec::new(0.0, 0.0, 1, 0.0, 0.0, 0.0),
            // 4.0 per target, radius 8.0, up to eight targets, no knockback.
            PackSkill::LifeDrain => Spec::new(8.0, 0.0, 8, 4.0, 0.0, 0.0),
        }
    }

    /// The morph the pack hangs this skill on (its `<name>_morph` registration).
    pub fn form_id(self) -> &'static str {
        match self {
            PackSkill::WitheriteHeadAssault | PackSkill::WitheriteHeavyStrike => {
                "boss_companions:witherite"
            }
            PackSkill::WarlingHeavyPunch | PackSkill::WarlingEchoShockwave => {
                "boss_companions:warling"
            }
            PackSkill::GuardiansHatchlingArrow
            | PackSkill::GuardiansHatchlingTidalBlessing
            | PackSkill::GuardiansHatchlingTidalDash => "boss_companions:guardians_hatchling",
            PackSkill::DragonWingEndurance
            | PackSkill::DragonWingBurst
            | PackSkill::DragonWingDive => "boss_companions:dragon",
            PackSkill::MiniSpudPoisonousSurprise | PackSkill::MiniSpudHealingBiscuit => {
                "boss_companions:mini_spud"
            }
            PackSkill::MirrorBladeCombo
            | PackSkill::ShadowSlash
            | PackSkill::DoppelPortal
            | PackSkill::SummonDoppelMinion
            | PackSkill::LifeDrain => "darkdoppelganger:dark_doppelganger",
        }
    }

    /// Whether the skill hits something, which decides if it needs a target.
    pub fn is_combat(self) -> bool {
        self.spec().damage > 0.0
    }
}

/// The shared 3-second gate every active skill of both packs answers to.
#[derive(Clone, Copy, Debug, Default, Eq, PartialEq)]
pub struct SharedGate {
    ready_at: u64,
}

/// Why a cast did not happen before the world was touched.
#[derive(Clone, Copy, Debug, Eq, PartialEq)]
pub enum Refusal {
    /// Still on the shared cooldown; the tick it frees up.
    CoolingDown { ready_at: u64 },
    /// The clock is so far ahead that the stamp would wrap.
    CooldownOverflow,
}

impl SharedGate {
    /// The tick at which the next cast may run, if this one is allowed now.
    pub fn begin(&self, now_tick: u64) -> Result<u64, Refusal> {
        if now_tick < self.ready_at {
            return Err(Refusal::CoolingDown {
                ready_at: self.ready_at,
            });
        }
        now_tick
            .checked_add(SHARED_COOLDOWN_TICKS)
            .ok_or(Refusal::CooldownOverflow)
    }

    /// Records a cast that really happened.
    pub fn commit(&mut self, ready_at: u64) {
        self.ready_at = ready_at;
    }

    /// Ticks left on the clock, for the "请等待 N 秒" reply.
    pub fn remaining(&self, now_tick: u64) -> u64 {
        self.ready_at.saturating_sub(now_tick)
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn poisonous_surprise_has_the_original_ten_five_eighty_five_split() {
        let mut counts = [0; 3];
        for roll in 0..100 {
            counts[match SpudOutcome::from_roll(roll) {
                SpudOutcome::Resource => 0,
                SpudOutcome::Explosion => 1,
                SpudOutcome::Creature => 2,
            }] += 1;
        }
        assert_eq!(counts, [10, 5, 85]);
        assert_eq!(SpudOutcome::from_roll(9), SpudOutcome::Resource);
        assert_eq!(SpudOutcome::from_roll(10), SpudOutcome::Explosion);
        assert_eq!(SpudOutcome::from_roll(15), SpudOutcome::Creature);
    }

    #[test]
    fn poisonous_surprise_has_the_original_reward_pools() {
        assert_eq!(SPUD_RESOURCES.len(), 11);
        assert_eq!(&SPUD_RESOURCES[..3], [
            "minecraft:diamond", "minecraft:emerald", "minecraft:netherite_ingot"
        ]);
        assert_eq!(SPUD_CREATURES.len(), 16);
        assert_eq!(SPUD_CREATURES[0], "minecraft:cow");
        assert_eq!(SPUD_CREATURES[15], "minecraft:slime");
        assert_eq!(SPUD_REWARD_COUNT, 15);
    }

    #[test]
    fn temporary_spud_tag_keeps_owner_and_exact_expiration() {
        let lease = SpudLease::start(42, 1100).unwrap();
        assert_eq!(SpudLease::from_tag(&lease.tag()), Some(lease));
        assert_eq!(SpudLease::from_tag("pet"), None);
        assert_eq!(SpudLease::from_tag("yuzhe:mini_spud:42"), None);
        assert!(!lease.expired(1399));
        assert!(lease.expired(1400));
        assert_eq!(SpudLease::start(42, u64::MAX), None);
    }

    #[test]
    fn every_skill_has_a_unique_name_and_form() {
        let mut names: Vec<&str> = PackSkill::ALL.iter().map(|s| s.name()).collect();
        names.sort_unstable();
        names.dedup();
        assert_eq!(names.len(), PackSkill::ALL.len());
        for skill in PackSkill::ALL {
            assert!(skill.form_id().contains(':'));
            assert!(skill.spec().max_targets >= 1);
        }
    }

    #[test]
    fn the_shared_gate_covers_all_skills_at_once() {
        let mut gate = SharedGate::default();
        let ready = gate.begin(100).expect("first cast is free");
        assert_eq!(ready, 100 + SHARED_COOLDOWN_TICKS);
        gate.commit(ready);
        // A different skill is refused: the cooldown is shared.
        assert_eq!(
            gate.begin(101),
            Err(Refusal::CoolingDown { ready_at: ready })
        );
        assert_eq!(gate.remaining(101), SHARED_COOLDOWN_TICKS - 1);
        assert_eq!(gate.begin(ready), Ok(ready + SHARED_COOLDOWN_TICKS));
    }

    #[test]
    fn a_clock_near_the_end_refuses_instead_of_wrapping() {
        let gate = SharedGate::default();
        assert_eq!(
            gate.begin(u64::MAX - 10),
            Err(Refusal::CooldownOverflow)
        );
    }

    #[test]
    fn the_pack_numbers_match_the_bytecode() {
        // "造成 15 点伤害和强力击退": 15.0f, 2.25 x 0.8, kb 1.5.
        let punch = PackSkill::WarlingHeavyPunch.spec();
        assert_eq!(punch.damage, 15.0);
        assert_eq!(punch.radius, 2.25);
        assert_eq!(punch.width, 0.8);
        assert_eq!(punch.knockback, 1.5);
        // Life drain: 4.0 per target, radius 8.0, at most eight.
        let drain = PackSkill::LifeDrain.spec();
        assert_eq!(drain.damage, 4.0);
        assert_eq!(drain.radius, 8.0);
        assert_eq!(drain.max_targets, 8);
        // The blade combo's follow-up is the only chained hit.
        assert_eq!(PackSkill::MirrorBladeCombo.spec().damage, 12.0);
        assert_eq!(PackSkill::MirrorBladeCombo.spec().follow_up, 8.0);
        let chained: Vec<&str> = PackSkill::ALL
            .iter()
            .filter(|s| s.spec().follow_up > 0.0)
            .map(|s| s.name())
            .collect();
        assert_eq!(chained, vec!["mirror_blade_combo"]);
        // Only the striking skills are combat; buffs and summons are not.
        let combat: Vec<&str> = PackSkill::ALL
            .iter()
            .filter(|s| s.is_combat())
            .map(|s| s.name())
            .collect();
        assert!(combat.contains(&"warling_heavy_punch"));
        assert!(combat.contains(&"life_drain"));
        assert!(!combat.contains(&"doppel_portal"));
        assert!(!combat.contains(&"tidal_blessing"));
    }

    #[test]
    fn the_two_packs_do_not_share_a_form() {
        let boss = PackSkill::WarlingHeavyPunch.form_id();
        let doppel = PackSkill::LifeDrain.form_id();
        assert_ne!(boss, doppel);
        assert!(boss.starts_with("boss_companions:"));
        assert!(doppel.starts_with("darkdoppelganger:"));
    }
}
