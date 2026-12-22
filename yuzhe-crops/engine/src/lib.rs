//! A standalone behavior core for the three initial Yuzhe sowing skills.
//!
//! This crate has no Horizon, Minecraft, Java, or third-party dependencies. The
//! adapter owns permissions, food, actor identity, tick time, and block mapping.
//! Each actor must retain its own [`PlayerState`]. See `CORE_NOTES.md` in the
//! parent directory for source provenance and assumptions beyond the lang text.
//!
//! # Adapter contract
//!
//! Run a cast and apply its returned food cost in the same authoritative actor
//! transaction. A successful cast reports a cost; it cannot deduct food through
//! [`CastContext`], which is only a snapshot. Pass a monotonic 20 Hz tick clock.
//! [`World::try_plant`] must perform a conditional, non-overwriting write, since
//! a host may change between the core's last read and the actual write.

#![forbid(unsafe_code)]
pub mod flight;
pub mod packs;

pub mod skills;

const RADIUS: f64 = 4.0;
const RADIUS_SQUARED: f64 = RADIUS * RADIUS;
const FOOD_COST: u8 = 1;
const COOLDOWN_TICKS: u64 = 40;

/// The first slice intentionally supports only these three skills.
#[derive(Clone, Copy, Debug, Eq, PartialEq)]
pub enum Skill {
    SowWheat,
    SowPotatoes,
    SowPumpkins,
}

impl Skill {
    fn parameters(self) -> (usize, Crop, usize) {
        match self {
            Self::SowWheat => (0, Crop::Wheat, 16),
            Self::SowPotatoes => (1, Crop::Potatoes, 16),
            Self::SowPumpkins => (2, Crop::Pumpkin, 12),
        }
    }
}

/// A newly sown crop, not a mature harvestable block.
///
/// The adapter maps `Pumpkin` to a newly planted pumpkin stem/seedling, not to a
/// full pumpkin fruit block. Growth, light, and hydration are host concerns.
#[derive(Clone, Copy, Debug, Eq, PartialEq)]
pub enum Crop {
    Wheat,
    Potatoes,
    Pumpkin,
}

/// Minimal occupancy categories used by the sowing algorithm.
///
/// Existing plants, fluids, replaceable vegetation, unavailable/unloaded cells,
/// and all unsupported blocks should map to `Other`, never to `Air`.
#[derive(Clone, Copy, Debug, Eq, PartialEq)]
pub enum Block {
    Air,
    Farmland,
    Other,
}

/// A block coordinate ordered as x, y, z.
pub type BlockPos = [i32; 3];

/// The host world's minimal synchronous interface.
pub trait World {
    /// Read without changing the world; unavailable cells must not appear empty.
    fn block(&self, pos: BlockPos) -> Block;

    /// Conditionally plant immediately above `soil`.
    ///
    /// Return `true` only if this call actually places one new crop. Return
    /// `false` without planting if the soil is not farmland, its above cell is
    /// not air, or a host restriction prevents placement. Never overwrite a
    /// block, and recheck these conditions atomically with placement (or run the
    /// entire cast on an exclusive world thread). Failed writes do not count
    /// against the successful-plant cap and are not retried in the same cast.
    fn try_plant(&mut self, soil: BlockPos, crop: Crop) -> bool;
}

/// Authoritative input snapshot for one actor and one cast.
#[derive(Clone, Copy, Debug, PartialEq)]
pub struct CastContext {
    /// World-space position. Each component must be finite and in the half-open
    /// interval `[i32::MIN, i32::MAX + 1)`. Radius is measured from this exact
    /// point to crop-cell centers; the origin is not floored first.
    pub origin: [f64; 3],
    pub food: u8,
    pub now_tick: u64,
    pub authorised: bool,
}

/// Per-actor, per-skill cooldown state. Default actors may cast at tick zero.
///
/// Keep this state across casts; do not share it across different actors or
/// rebuild it for each request. Rejected casts do not modify it.
#[derive(Debug, Default, Eq, PartialEq)]
pub struct PlayerState {
    ready_at: [u64; 3],
}

#[derive(Clone, Copy, Debug, Eq, PartialEq)]
pub struct CastOutcome {
    /// Number of successful host writes, never the number of attempts.
    pub planted: usize,
    /// One food point per successful cast, not per planted block. The adapter
    /// must deduct it exactly once before allowing another cast for this actor.
    pub food_cost: u8,
    /// Inclusive next permitted tick for this particular skill and actor.
    pub ready_at: u64,
}

/// A refusal leaves actor state unchanged and charges no food.
#[derive(Clone, Copy, Debug, Eq, PartialEq)]
pub enum Refusal {
    Unauthorised,
    InvalidPosition,
    InsufficientFood,
    CoolingDown { ready_at: u64 },
    /// No crop was planted: either no candidate was eligible, eligibility
    /// changed during the scan, or every conditional host write failed.
    NoEligibleTargets,
    /// `now_tick + 40` would overflow. Reject before any world access rather
    /// than wrap or silently shorten the cooldown near the end of the clock.
    CooldownOverflow,
}

impl PlayerState {
    /// Sow the requested crop on nearby empty farmland.
    ///
    /// Precondition checks occur in this order: permission, position, food,
    /// existing cooldown, representable new cooldown. Any failure in those
    /// checks performs **no world reads or writes**. Candidate scanning is
    /// bounded by 9 x 9 x 9 cells, including an exact distance-4 boundary.
    /// Candidates are ordered by squared distance, then lexicographic crop
    /// coordinates `(x, y, z)`, and revalidated immediately before writing.
    /// At most 16/16/12 successful writes are performed. All-failed/empty casts
    /// incur no cost and no cooldown; partial success incurs the normal cost.
    pub fn cast<W: World>(
        &mut self,
        skill: Skill,
        ctx: CastContext,
        world: &mut W,
    ) -> Result<CastOutcome, Refusal> {
        if !ctx.authorised {
            return Err(Refusal::Unauthorised);
        }
        let bounds = scan_bounds(ctx.origin).ok_or(Refusal::InvalidPosition)?;
        if ctx.food < FOOD_COST {
            return Err(Refusal::InsufficientFood);
        }
        let (index, crop, cap) = skill.parameters();
        if ctx.now_tick < self.ready_at[index] {
            return Err(Refusal::CoolingDown {
                ready_at: self.ready_at[index],
            });
        }
        let ready_at = ctx
            .now_tick
            .checked_add(COOLDOWN_TICKS)
            .ok_or(Refusal::CooldownOverflow)?;

        let mut candidates = Vec::new();
        for x in bounds[0].0..=bounds[0].1 {
            for y in bounds[1].0..=bounds[1].1 {
                for z in bounds[2].0..=bounds[2].1 {
                    let cell = [x, y, z];
                    // scan_bounds excludes i32::MIN on the crop-cell y axis.
                    let soil = [x, y - 1, z];
                    let distance_squared = squared_distance(cell, ctx.origin);
                    if distance_squared <= RADIUS_SQUARED && eligible(world, soil, cell) {
                        candidates.push(Candidate {
                            cell,
                            soil,
                            distance_squared,
                        });
                    }
                }
            }
        }
        candidates.sort_unstable_by(|a, b| {
            a.distance_squared
                .total_cmp(&b.distance_squared)
                .then_with(|| a.cell.cmp(&b.cell))
        });

        let mut planted = 0;
        for target in candidates {
            if eligible(world, target.soil, target.cell) && world.try_plant(target.soil, crop) {
                planted += 1;
                if planted == cap {
                    break;
                }
            }
        }
        if planted == 0 {
            return Err(Refusal::NoEligibleTargets);
        }
        self.ready_at[index] = ready_at;
        Ok(CastOutcome {
            planted,
            food_cost: FOOD_COST,
            ready_at,
        })
    }
}

struct Candidate {
    cell: BlockPos,
    soil: BlockPos,
    distance_squared: f64,
}

fn scan_bounds(origin: [f64; 3]) -> Option<[(i32, i32); 3]> {
    let min = f64::from(i32::MIN);
    let max = f64::from(i32::MAX);
    let mut bounds = [(0, 0); 3];
    for axis in 0..3 {
        let value = origin[axis];
        if !value.is_finite() || value < min || value >= max + 1.0 {
            return None;
        }
        // The crop's center is cell + 0.5. Clip instead of adding offsets to
        // i32 coordinates; this also preserves reachable cells near the edges.
        let lowest_cell = if axis == 1 { min + 1.0 } else { min };
        let low = (value - RADIUS - 0.5).ceil().max(lowest_cell);
        let high = (value + RADIUS - 0.5).floor().min(max);
        bounds[axis] = (low as i32, high as i32);
    }
    Some(bounds)
}

fn squared_distance(cell: BlockPos, origin: [f64; 3]) -> f64 {
    let dx = f64::from(cell[0]) + 0.5 - origin[0];
    let dy = f64::from(cell[1]) + 0.5 - origin[1];
    let dz = f64::from(cell[2]) + 0.5 - origin[2];
    dx * dx + dy * dy + dz * dz
}

fn eligible<W: World>(world: &W, soil: BlockPos, cell: BlockPos) -> bool {
    world.block(soil) == Block::Farmland && world.block(cell) == Block::Air
}

#[cfg(test)]
mod tests;

