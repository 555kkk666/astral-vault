//! Framing shared by the nine remaining Yuzhe skills (six farming, three combat).
//!
//! The three sowing skills keep their own richer algorithm in the crate root.
//! Everything here is deliberately host-free: the adapter maps block names,
//! plants, harvests and damages, while this module owns the numbers from the
//! mod's published skill text, the deterministic target order, and the
//! food/cooldown gate so those cannot drift per skill.

use crate::{BlockPos, Refusal};

pub const TOXIC_DAMAGE: f32 = 4.0;
pub const TOXIC_POISON_TICKS: i32 = 120;
pub const TOXIC_POISON_AMPLIFIER: i32 = 1;

/// Return eligible mobs within reach in distance order, using their stable UUID
/// to break ties. The host filters out dead, tame and allied mobs first.
pub fn toxic_targets(
    origin: [f64; 3],
    candidates: impl IntoIterator<Item = (u32, u128, [f64; 3])>,
) -> Vec<u32> {
    let spec = Skill::ToxicBurst.spec();
    let radius_squared = spec.radius * spec.radius;
    let mut nearby: Vec<_> = candidates
        .into_iter()
        .filter_map(|(id, uuid, position)| {
            let distance_squared: f64 = position
                .into_iter()
                .zip(origin)
                .map(|(a, b)| (a - b).powi(2))
                .sum();
            (distance_squared <= radius_squared).then_some((distance_squared, uuid, id))
        })
        .collect();
    nearby.sort_unstable_by(|a, b| a.0.total_cmp(&b.0).then(a.1.cmp(&b.1)));
    nearby
        .into_iter()
        .take(spec.max_targets)
        .map(|(_, _, id)| id)
        .collect()
}

/// The skills covered by this module, in a stable index order.
#[derive(Clone, Copy, Debug, Eq, PartialEq)]
pub enum Skill {
    CultivateCarrots,
    NourishBeetroots,
    GrowthRain,
    HarvestAndReplant,
    CultivateNetherWart,
    GiantPotatoSlam,
    ToxicBurst,
    SunlitGrowth,
    DevouringVortex,
}

/// The numbers the original mod's skill text gives for one skill.
#[derive(Clone, Copy, Debug, PartialEq)]
pub struct Spec {
    /// Euclidean radius, measured from the caster's exact position to a cell
    /// centre, as the sowing skills do.
    pub radius: f64,
    /// Cap on successful writes / damaged targets in one cast.
    pub max_targets: usize,
    /// Food points the cast costs when it does anything at all.
    pub food: u8,
    /// Cooldown in ticks, at the game's 20 ticks per second.
    pub cooldown_ticks: u64,
}

impl Spec {
    const fn new(radius: f64, max_targets: usize, food: u8, seconds: u64) -> Self {
        Self {
            radius,
            max_targets,
            food,
            cooldown_ticks: seconds * 20,
        }
    }
}

impl Skill {
    pub const ALL: [Skill; 9] = [
        Skill::CultivateCarrots,
        Skill::NourishBeetroots,
        Skill::GrowthRain,
        Skill::HarvestAndReplant,
        Skill::CultivateNetherWart,
        Skill::GiantPotatoSlam,
        Skill::ToxicBurst,
        Skill::SunlitGrowth,
        Skill::DevouringVortex,
    ];

    /// The name the command and the replies use.
    pub fn name(self) -> &'static str {
        match self {
            Skill::CultivateCarrots => "cultivate_carrots",
            Skill::NourishBeetroots => "nourish_beetroots",
            Skill::GrowthRain => "growth_rain",
            Skill::HarvestAndReplant => "harvest_and_replant",
            Skill::CultivateNetherWart => "cultivate_nether_wart",
            Skill::GiantPotatoSlam => "giant_potato_slam",
            Skill::ToxicBurst => "toxic_burst",
            Skill::SunlitGrowth => "sunlit_growth",
            Skill::DevouringVortex => "devouring_vortex",
        }
    }

    /// The index [`Gate`] keys on. Stable for the life of this crate.
    pub fn index(self) -> usize {
        match self {
            Skill::CultivateCarrots => 0,
            Skill::NourishBeetroots => 1,
            Skill::GrowthRain => 2,
            Skill::HarvestAndReplant => 3,
            Skill::CultivateNetherWart => 4,
            Skill::GiantPotatoSlam => 5,
            Skill::ToxicBurst => 6,
            Skill::SunlitGrowth => 7,
            Skill::DevouringVortex => 8,
        }
    }

    /// Radius, cap, food and cooldown exactly as the mod's skill text states.
    pub fn spec(self) -> Spec {
        match self {
            // 半径 4、上限 12、饥饿 1、冷却 3 秒，整地后播种。
            Skill::CultivateCarrots => Spec::new(4.0, 12, 1, 3),
            // 半径 4、上限 16、饥饿 1、冷却 2 秒，播种或催熟一级。
            Skill::NourishBeetroots => Spec::new(4.0, 16, 1, 2),
            // 半径 5、上限 16、饥饿 1、冷却 3 秒，保湿/催熟且不耗水。
            Skill::GrowthRain => Spec::new(5.0, 16, 1, 3),
            // 半径 5、上限 24、饥饿 1、冷却 4 秒，收获后补种。
            Skill::HarvestAndReplant => Spec::new(5.0, 24, 1, 4),
            // 半径 4、上限 16、饥饿 1、冷却 3 秒，灵魂沙上种/催熟。
            Skill::CultivateNetherWart => Spec::new(4.0, 16, 1, 3),
            // 半径 3.5、上限 16、饥饿 2、冷却 5 秒，伤害 8、击退 1.2，不作用于 BOSS。
            Skill::GiantPotatoSlam => Spec::new(3.5, 16, 2, 5),
            // 半径 4、上限 16、饥饿 1、冷却 4 秒，伤害 4 并附中毒 II 6 秒。
            Skill::ToxicBurst => Spec::new(4.0, 16, 1, 4),
            // 半径 5、上限 12、饥饿 2、冷却 5 秒，每株至多推进 2 个生长阶段。
            Skill::SunlitGrowth => Spec::new(5.0, 12, 2, 5),
            // 前方 6 格、上限 8、饥饿 1、冷却 5 秒，伤害 6，每个命中目标回血 1 点、至多 4 点。
            Skill::DevouringVortex => Spec::new(6.0, 8, 1, 5),
        }
    }

    /// True for the skills that hit entities instead of blocks.
    pub fn is_combat(self) -> bool {
        matches!(
            self,
            Skill::GiantPotatoSlam | Skill::ToxicBurst | Skill::DevouringVortex
        )
    }
}

/// One candidate cell, nearest first within the radius.
#[derive(Clone, Copy, Debug, PartialEq)]
pub struct Target {
    pub cell: BlockPos,
    pub distance_squared: f64,
}

/// Every cell whose centre lies within `radius` of `origin`, nearest first and
/// then lexicographic by `(x, y, z)` so the order never depends on hash or
/// iteration order. `None` when the origin is not a usable position.
pub fn targets(origin: [f64; 3], radius: f64) -> Option<Vec<Target>> {
    if !radius.is_finite() || radius < 0.0 {
        return None;
    }
    let mut cells = Vec::new();
    let min = f64::from(i32::MIN);
    let max = f64::from(i32::MAX);
    let mut bounds = [(0, 0); 3];
    for axis in 0..3 {
        let value = origin[axis];
        if !value.is_finite() || value < min || value >= max + 1.0 {
            return None;
        }
        let lowest = if axis == 1 { min + 1.0 } else { min };
        let low = (value - radius - 0.5).ceil().max(lowest);
        let high = (value + radius - 0.5).floor().min(max);
        if low > high {
            return Some(Vec::new());
        }
        bounds[axis] = (low as i32, high as i32);
    }
    let limit = radius * radius;
    for x in bounds[0].0..=bounds[0].1 {
        for y in bounds[1].0..=bounds[1].1 {
            for z in bounds[2].0..=bounds[2].1 {
                let cell = [x, y, z];
                let dx = f64::from(x) + 0.5 - origin[0];
                let dy = f64::from(y) + 0.5 - origin[1];
                let dz = f64::from(z) + 0.5 - origin[2];
                let distance_squared = dx * dx + dy * dy + dz * dz;
                if distance_squared <= limit {
                    cells.push(Target {
                        cell,
                        distance_squared,
                    });
                }
            }
        }
    }
    cells.sort_unstable_by(|a, b| {
        a.distance_squared
            .total_cmp(&b.distance_squared)
            .then_with(|| a.cell.cmp(&b.cell))
    });
    Some(cells)
}

/// Per-actor, per-skill cooldown gate for the skills in this module.
///
/// `begin` is checked before any world access. `commit` is called only when the
/// cast did something, so an empty cast neither costs food nor starts a
/// cooldown. Rejected casts leave the gate untouched.
#[derive(Debug, Default, Eq, PartialEq)]
pub struct Gate {
    ready_at: [u64; 9],
}

impl Gate {
    /// Check permission, food, cooldown and overflow, in that order, and return
    /// the tick this skill would be ready at if it commits.
    pub fn begin(
        &self,
        skill: Skill,
        now_tick: u64,
        food: u8,
    ) -> Result<u64, Refusal> {
        let spec = skill.spec();
        if food < spec.food {
            return Err(Refusal::InsufficientFood);
        }
        let index = skill.index();
        if now_tick < self.ready_at[index] {
            return Err(Refusal::CoolingDown {
                ready_at: self.ready_at[index],
            });
        }
        now_tick
            .checked_add(spec.cooldown_ticks)
            .ok_or(Refusal::CooldownOverflow)
    }

    /// Start the cooldown returned by [`Gate::begin`].
    pub fn commit(&mut self, skill: Skill, ready_at: u64) {
        self.ready_at[skill.index()] = ready_at;
    }

    /// How many ticks are left before `skill` may be used again, zero when
    /// ready.
    pub fn remaining(&self, skill: Skill, now_tick: u64) -> u64 {
        self.ready_at[skill.index()].saturating_sub(now_tick)
    }
}

#[cfg(test)]
mod tests {
    #[test]
    fn toxic_burst_uses_player_position_and_nearest_sixteen() {
        let origin = [10.25, 63.0, -2.75];
        let mut candidates: Vec<_> = (1..=17)
            .rev()
            .map(|id| (id, u128::from(id), [10.25 + f64::from(id) * 0.2, 63.0, -2.75]))
            .collect();
        candidates.extend([
            (100, 100, [14.26, 63.0, -2.75]),
            (101, 101, [10.25, f64::NAN, -2.75]),
        ]);
        assert_eq!(toxic_targets(origin, candidates), (1..=16).collect::<Vec<_>>());
    }

    #[test]
    fn toxic_burst_breaks_distance_ties_by_uuid_and_includes_exact_radius() {
        let candidates = [
            (31, 3, [4.0, 0.0, 0.0]),
            (32, 2, [0.0, 4.0, 0.0]),
            (33, 1, [0.0, 0.0, -4.0]),
            (34, 4, [0.0, 0.0, 4.0001]),
        ];
        assert_eq!(toxic_targets([0.0; 3], candidates), vec![33, 32, 31]);
    }
    use super::*;

    #[test]
    fn specs_match_the_published_skill_text() {
        let expected = [
            (Skill::CultivateCarrots, 4.0, 12, 1, 60),
            (Skill::NourishBeetroots, 4.0, 16, 1, 40),
            (Skill::GrowthRain, 5.0, 16, 1, 60),
            (Skill::HarvestAndReplant, 5.0, 24, 1, 80),
            (Skill::CultivateNetherWart, 4.0, 16, 1, 60),
            (Skill::GiantPotatoSlam, 3.5, 16, 2, 100),
            (Skill::ToxicBurst, 4.0, 16, 1, 80),
        ];
        for (skill, radius, max_targets, food, cooldown_ticks) in expected {
            let spec = skill.spec();
            assert_eq!(spec.radius, radius, "{}", skill.name());
            assert_eq!(spec.max_targets, max_targets, "{}", skill.name());
            assert_eq!(spec.food, food, "{}", skill.name());
            assert_eq!(spec.cooldown_ticks, cooldown_ticks, "{}", skill.name());
        }
    }

    #[test]
    fn indices_are_unique_and_in_range() {
        let mut seen = [false; 9];
        for skill in Skill::ALL {
            let index = skill.index();
            assert!(!seen[index], "duplicate index for {}", skill.name());
            seen[index] = true;
        }
        assert!(seen.iter().all(|s| *s));
    }

    #[test]
    fn targets_are_sorted_nearest_first_then_lexicographic() {
        let cells = targets([0.5, 0.5, 0.5], 1.0).expect("origin is usable");
        let mut previous: Option<Target> = None;
        for target in &cells {
            if let Some(last) = previous {
                let ordered = last.distance_squared < target.distance_squared
                    || (last.distance_squared == target.distance_squared
                        && last.cell < target.cell);
                assert!(ordered, "{last:?} then {target:?}");
            }
            previous = Some(*target);
        }
        // The caster's own cell is distance zero and therefore first.
        assert_eq!(cells[0].cell, [0, 0, 0]);
    }

    #[test]
    fn targets_stay_inside_the_radius_and_are_deterministic() {
        let origin = [12.25, 70.0, -31.5];
        let first = targets(origin, 4.0).expect("usable origin");
        let second = targets(origin, 4.0).expect("usable origin");
        assert_eq!(first, second);
        assert!(!first.is_empty());
        for target in &first {
            assert!(target.distance_squared <= 16.0);
        }
        let farther = targets(origin, 5.0).expect("usable origin");
        assert!(farther.len() > first.len(), "a larger radius sees more cells");
    }

    #[test]
    fn target_scan_rejects_unusable_origins() {
        assert_eq!(targets([f64::NAN, 0.0, 0.0], 4.0), None);
        assert_eq!(targets([f64::INFINITY, 0.0, 0.0], 4.0), None);
        assert_eq!(targets([0.0, 0.0, 0.0], f64::NAN), None);
        assert_eq!(targets([0.0, 0.0, 0.0], -1.0), None);
        assert_eq!(targets([f64::from(i32::MAX) + 1.0, 0.0, 0.0], 4.0), None);
    }

    #[test]
    fn food_is_checked_before_the_cooldown() {
        let mut gate = Gate::default();
        gate.commit(Skill::GrowthRain, 100);
        // Cooling down, and too hungry: food is the error the caster sees.
        assert_eq!(
            gate.begin(Skill::GrowthRain, 50, 0),
            Err(Refusal::InsufficientFood)
        );
        assert_eq!(
            gate.begin(Skill::GrowthRain, 50, 1),
            Err(Refusal::CoolingDown { ready_at: 100 })
        );
    }

    #[test]
    fn cooldowns_are_independent_per_skill() {
        let mut gate = Gate::default();
        gate.commit(Skill::GiantPotatoSlam, 200);
        assert_eq!(gate.remaining(Skill::GiantPotatoSlam, 150), 50);
        assert_eq!(gate.remaining(Skill::ToxicBurst, 150), 0);
        assert_eq!(gate.begin(Skill::ToxicBurst, 150, 1), Ok(230));
        assert_eq!(gate.begin(Skill::GiantPotatoSlam, 150, 2), Err(Refusal::CoolingDown { ready_at: 200 }));
    }

    #[test]
    fn a_cast_that_did_nothing_leaves_the_gate_untouched() {
        let mut gate = Gate::default();
        let ready_at = gate.begin(Skill::HarvestAndReplant, 40, 1).expect("ready");
        // No commit: nothing was harvested.
        assert_eq!(gate.remaining(Skill::HarvestAndReplant, 40), 0);
        assert_eq!(gate.ready_at[Skill::HarvestAndReplant.index()], 0);
        // The next cast still starts a fresh cooldown from the current tick.
        assert_eq!(gate.begin(Skill::HarvestAndReplant, 41, 1), Ok(ready_at + 1));
    }

    #[test]
    fn committing_sets_the_exact_ready_tick() {
        let mut gate = Gate::default();
        let ready_at = gate.begin(Skill::CultivateCarrots, 1_000, 20).expect("ready");
        assert_eq!(ready_at, 1_060);
        gate.commit(Skill::CultivateCarrots, ready_at);
        assert_eq!(gate.remaining(Skill::CultivateCarrots, 1_000), 60);
        assert_eq!(gate.remaining(Skill::CultivateCarrots, 1_060), 0);
    }

    #[test]
    fn cooldown_overflow_is_refused_instead_of_wrapping() {
        let gate = Gate::default();
        assert_eq!(
            gate.begin(Skill::GiantPotatoSlam, u64::MAX - 99, 20),
            Err(Refusal::CooldownOverflow)
        );
        // Exactly representable is fine.
        assert_eq!(
            gate.begin(Skill::GiantPotatoSlam, u64::MAX - 100, 20),
            Ok(u64::MAX)
        );
    }

    #[test]
    fn sleep_specs_cost_two_food_only_for_the_heavy_skills() {
        for skill in Skill::ALL {
            let expected = match skill {
                Skill::GiantPotatoSlam | Skill::SunlitGrowth => 2,
                _ => 1,
            };
            assert_eq!(skill.spec().food, expected, "{}", skill.name());
        }
    }

    #[test]
    fn combat_skills_are_exactly_the_three_damaging_ones() {
        assert!(Skill::GiantPotatoSlam.is_combat());
        assert!(Skill::ToxicBurst.is_combat());
        assert!(Skill::DevouringVortex.is_combat());
        for skill in Skill::ALL {
            if skill != Skill::GiantPotatoSlam
                && skill != Skill::ToxicBurst
                && skill != Skill::DevouringVortex
            {
                assert!(!skill.is_combat(), "{}", skill.name());
            }
        }
    }
}
