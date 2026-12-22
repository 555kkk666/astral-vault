use super::*;
use std::cell::Cell;
use std::collections::{BTreeMap, BTreeSet};

#[derive(Default)]
struct TestWorld {
    blocks: BTreeMap<BlockPos, Block>,
    failures: BTreeSet<BlockPos>,
    attempts: Vec<(BlockPos, Crop)>,
    planted: Vec<(BlockPos, Crop)>,
    reads: Cell<usize>,
    change_after_first_success: Option<(BlockPos, Block)>,
}

impl TestWorld {
    fn soil(&mut self, soil: BlockPos) {
        self.blocks.insert(soil, Block::Farmland);
    }

    fn flat() -> Self {
        let mut world = Self::default();
        for x in -6..=6 {
            for z in -6..=6 {
                world.soil([x, 0, z]);
            }
        }
        world
    }

    fn reset_observations(&mut self) {
        self.reads.set(0);
        self.attempts.clear();
        self.planted.clear();
    }

    fn assert_untouched(&self) {
        assert_eq!(self.reads.get(), 0, "preconditions must precede reads");
        assert!(self.attempts.is_empty());
        assert!(self.planted.is_empty());
    }
}

impl World for TestWorld {
    fn block(&self, pos: BlockPos) -> Block {
        self.reads.set(self.reads.get() + 1);
        self.blocks.get(&pos).copied().unwrap_or(Block::Air)
    }

    fn try_plant(&mut self, soil: BlockPos, crop: Crop) -> bool {
        self.attempts.push((soil, crop));
        let cell = [soil[0], soil[1].checked_add(1).unwrap(), soil[2]];
        assert_eq!(self.block(soil), Block::Farmland);
        assert_eq!(self.block(cell), Block::Air, "never overwrite a plant");
        if self.failures.contains(&soil) {
            return false;
        }
        self.blocks.insert(cell, Block::Other);
        self.planted.push((soil, crop));
        if self.planted.len() == 1 {
            if let Some((pos, block)) = self.change_after_first_success.take() {
                self.blocks.insert(pos, block);
            }
        }
        true
    }
}

fn context(now_tick: u64) -> CastContext {
    CastContext {
        origin: [0.5, 1.5, 0.5],
        food: 1,
        now_tick,
        authorised: true,
    }
}

fn cast_at(origin: [f64; 3], world: &mut TestWorld) -> Result<CastOutcome, Refusal> {
    PlayerState::default().cast(
        Skill::SowWheat,
        CastContext {
            origin,
            ..context(0)
        },
        world,
    )
}

#[test]
fn each_skill_has_correct_crop_cap_cost_and_cooldown() {
    for (skill, crop, cap) in [
        (Skill::SowWheat, Crop::Wheat, 16),
        (Skill::SowPotatoes, Crop::Potatoes, 16),
        (Skill::SowPumpkins, Crop::Pumpkin, 12),
    ] {
        let mut world = TestWorld::flat();
        let outcome = PlayerState::default()
            .cast(skill, context(123), &mut world)
            .unwrap();
        assert_eq!(
            outcome,
            CastOutcome {
                planted: cap,
                food_cost: 1,
                ready_at: 163,
            }
        );
        assert_eq!(world.attempts.len(), cap);
        assert_eq!(world.planted.len(), cap);
        assert!(world.planted.iter().all(|(_, actual)| *actual == crop));
    }
}

#[test]
fn default_state_can_cast_at_tick_zero() {
    let mut world = TestWorld::default();
    world.soil([0, 0, 0]);
    let result = PlayerState::default()
        .cast(Skill::SowWheat, context(0), &mut world)
        .unwrap();
    assert_eq!(result.planted, 1);
    assert_eq!(result.ready_at, 40);
}

#[test]
fn fewer_targets_plant_all_and_charge_only_one_food_point() {
    for food in [1, 2, u8::MAX] {
        let mut world = TestWorld::default();
        for x in 0..3 {
            world.soil([x, 0, 0]);
        }
        let result = PlayerState::default()
            .cast(
                Skill::SowWheat,
                CastContext { food, ..context(5) },
                &mut world,
            )
            .unwrap();
        assert_eq!(result.planted, 3);
        assert_eq!(result.food_cost, 1);
    }
}

#[test]
fn unauthorised_cast_does_not_access_world_or_change_state() {
    let mut world = TestWorld::flat();
    let mut state = PlayerState::default();
    assert_eq!(
        state.cast(
            Skill::SowWheat,
            CastContext {
                authorised: false,
                ..context(0)
            },
            &mut world,
        ),
        Err(Refusal::Unauthorised)
    );
    world.assert_untouched();
    assert_eq!(state, PlayerState::default());
}

#[test]
fn insufficient_food_does_not_access_world_or_change_state() {
    let mut world = TestWorld::flat();
    let mut state = PlayerState::default();
    assert_eq!(
        state.cast(
            Skill::SowPotatoes,
            CastContext {
                food: 0,
                ..context(0)
            },
            &mut world,
        ),
        Err(Refusal::InsufficientFood)
    );
    world.assert_untouched();
    assert_eq!(state, PlayerState::default());
}

#[test]
fn nonfinite_and_out_of_domain_origins_are_rejected_on_every_axis() {
    for value in [
        f64::NAN,
        f64::INFINITY,
        f64::NEG_INFINITY,
        f64::MAX,
        -f64::MAX,
        f64::from(i32::MIN) - 0.5,
        f64::from(i32::MAX) + 1.0,
    ] {
        for axis in 0..3 {
            let mut origin = context(0).origin;
            origin[axis] = value;
            let mut world = TestWorld::flat();
            let mut state = PlayerState::default();
            assert_eq!(
                state.cast(
                    Skill::SowWheat,
                    CastContext {
                        origin,
                        ..context(0)
                    },
                    &mut world,
                ),
                Err(Refusal::InvalidPosition),
                "axis={axis}, value={value}"
            );
            world.assert_untouched();
            assert_eq!(state, PlayerState::default());
        }
    }
}

#[test]
fn precondition_refusal_precedence_is_stable() {
    let mut world = TestWorld::flat();
    let mut ctx = CastContext {
        origin: [f64::NAN; 3],
        food: 0,
        now_tick: u64::MAX,
        authorised: false,
    };
    let mut state = PlayerState::default();
    assert_eq!(
        state.cast(Skill::SowWheat, ctx, &mut world),
        Err(Refusal::Unauthorised)
    );
    ctx.authorised = true;
    assert_eq!(
        state.cast(Skill::SowWheat, ctx, &mut world),
        Err(Refusal::InvalidPosition)
    );
    ctx.origin = context(0).origin;
    assert_eq!(
        state.cast(Skill::SowWheat, ctx, &mut world),
        Err(Refusal::InsufficientFood)
    );
    ctx.food = 1;
    assert_eq!(
        state.cast(Skill::SowWheat, ctx, &mut world),
        Err(Refusal::CooldownOverflow)
    );
    world.assert_untouched();
}

#[test]
fn cooldown_refuses_before_deadline_without_any_world_access() {
    let mut world = TestWorld::flat();
    let mut state = PlayerState::default();
    state.cast(Skill::SowWheat, context(10), &mut world).unwrap();
    let saved = state.ready_at;
    for now_tick in [0, 10, 11, 49] {
        world.reset_observations();
        assert_eq!(
            state.cast(Skill::SowWheat, context(now_tick), &mut world),
            Err(Refusal::CoolingDown { ready_at: 50 })
        );
        assert_eq!(state.ready_at, saved);
        world.assert_untouched();
    }
}

#[test]
fn exact_cooldown_boundary_is_permitted() {
    let mut world = TestWorld::flat();
    let mut state = PlayerState::default();
    state.cast(Skill::SowWheat, context(10), &mut world).unwrap();
    let result = state.cast(Skill::SowWheat, context(50), &mut world).unwrap();
    assert_eq!(result.planted, 16);
    assert_eq!(result.ready_at, 90);
}

#[test]
fn cooldowns_are_separate_for_each_skill() {
    let mut world = TestWorld::flat();
    let mut state = PlayerState::default();
    for skill in [Skill::SowWheat, Skill::SowPotatoes, Skill::SowPumpkins] {
        let outcome = state.cast(skill, context(0), &mut world).unwrap();
        assert_eq!(outcome.ready_at, 40);
    }
    assert_eq!(state.ready_at, [40, 40, 40]);
    assert_eq!(world.planted.len(), 44);
}

#[test]
fn different_actor_states_have_independent_cooldowns() {
    let mut world = TestWorld::flat();
    let mut alice = PlayerState::default();
    let mut bob = PlayerState::default();
    alice.cast(Skill::SowWheat, context(0), &mut world).unwrap();
    let result = bob.cast(Skill::SowWheat, context(1), &mut world).unwrap();
    assert_eq!(result.planted, 16);
    assert_eq!(alice.ready_at, [40, 0, 0]);
    assert_eq!(bob.ready_at, [41, 0, 0]);
}

#[test]
fn empty_world_does_not_charge_or_start_cooldown() {
    let mut world = TestWorld::default();
    let mut state = PlayerState::default();
    assert_eq!(
        state.cast(Skill::SowWheat, context(500), &mut world),
        Err(Refusal::NoEligibleTargets)
    );
    assert!(world.attempts.is_empty());
    assert_eq!(state, PlayerState::default());
    world.soil([0, 0, 0]);
    assert!(state.cast(Skill::SowWheat, context(500), &mut world).is_ok());
}

#[test]
fn no_success_preserves_preexisting_expired_cooldowns() {
    let mut world = TestWorld::default();
    world.soil([0, 0, 0]);
    let mut state = PlayerState::default();
    state.cast(Skill::SowWheat, context(0), &mut world).unwrap();
    assert_eq!(
        state.cast(Skill::SowWheat, context(100), &mut world),
        Err(Refusal::NoEligibleTargets)
    );
    assert_eq!(state.ready_at, [40, 0, 0]);
}

#[test]
fn blocked_cells_and_nonfarmland_never_receive_writes() {
    let mut world = TestWorld::default();
    world.soil([0, 0, 0]);
    world.blocks.insert([0, 1, 0], Block::Other);
    world.soil([1, 0, 0]);
    world.blocks.insert([1, 1, 0], Block::Farmland);
    world.blocks.insert([1, 2, 0], Block::Other); // also block the upper farmland
    world.blocks.insert([2, 0, 0], Block::Other);
    assert_eq!(
        PlayerState::default().cast(Skill::SowWheat, context(0), &mut world),
        Err(Refusal::NoEligibleTargets)
    );
    assert!(world.attempts.is_empty());
    assert_eq!(world.blocks.get(&[0, 1, 0]), Some(&Block::Other));
    assert_eq!(world.blocks.get(&[1, 1, 0]), Some(&Block::Farmland));
}

#[test]
fn occupied_crops_are_never_overwritten_by_a_different_skill() {
    let mut world = TestWorld::default();
    world.soil([0, 0, 0]);
    let mut state = PlayerState::default();
    state.cast(Skill::SowWheat, context(0), &mut world).unwrap();
    world.reset_observations();
    assert_eq!(
        state.cast(Skill::SowPotatoes, context(0), &mut world),
        Err(Refusal::NoEligibleTargets)
    );
    assert!(world.attempts.is_empty());
}

#[test]
fn failed_writes_do_not_count_toward_cap_and_are_not_retried() {
    let mut world = TestWorld::flat();
    for soil in [[0, 0, 0], [-1, 0, 0], [0, 0, -1], [0, 0, 1], [1, 0, 0]] {
        world.failures.insert(soil);
    }
    let result = PlayerState::default()
        .cast(Skill::SowWheat, context(0), &mut world)
        .unwrap();
    assert_eq!(result.planted, 16);
    assert_eq!(world.attempts.len(), 21);
    assert_eq!(world.planted.len(), 16);
    let unique: BTreeSet<_> = world.attempts.iter().map(|(soil, _)| *soil).collect();
    assert_eq!(unique.len(), world.attempts.len());
    for failed in &world.failures {
        assert!(!world.planted.iter().any(|(soil, _)| soil == failed));
    }
}

#[test]
fn every_host_write_failing_refuses_without_cooldown() {
    let mut world = TestWorld::flat();
    world.failures.extend(world.blocks.keys().copied());
    let mut state = PlayerState::default();
    assert_eq!(
        state.cast(Skill::SowWheat, context(0), &mut world),
        Err(Refusal::NoEligibleTargets)
    );
    assert_eq!(world.attempts.len(), 49);
    assert!(world.planted.is_empty());
    assert_eq!(state, PlayerState::default());
    world.failures.clear();
    assert!(state.cast(Skill::SowWheat, context(0), &mut world).is_ok());
}

#[test]
fn partial_host_success_still_charges_normal_cost_and_cooldown() {
    let mut world = TestWorld::default();
    for x in 0..3 {
        world.soil([x, 0, 0]);
    }
    world.failures.extend([[0, 0, 0], [1, 0, 0]]);
    let result = PlayerState::default()
        .cast(Skill::SowPumpkins, context(25), &mut world)
        .unwrap();
    assert_eq!(result, CastOutcome { planted: 1, food_cost: 1, ready_at: 65 });
    assert_eq!(world.attempts.len(), 3);
}

#[test]
fn revalidates_air_after_an_earlier_host_write_changes_a_later_target() {
    let mut world = TestWorld::default();
    world.soil([0, 0, 0]);
    world.soil([1, 0, 0]);
    world.change_after_first_success = Some(([1, 1, 0], Block::Other));
    let result = PlayerState::default()
        .cast(Skill::SowWheat, context(0), &mut world)
        .unwrap();
    assert_eq!(result.planted, 1);
    assert_eq!(world.attempts, vec![([0, 0, 0], Crop::Wheat)]);
    assert_eq!(world.blocks.get(&[1, 1, 0]), Some(&Block::Other));
}

#[test]
fn revalidates_soil_after_an_earlier_host_write_changes_a_later_target() {
    let mut world = TestWorld::default();
    world.soil([0, 0, 0]);
    world.soil([1, 0, 0]);
    world.change_after_first_success = Some(([1, 0, 0], Block::Other));
    let result = PlayerState::default()
        .cast(Skill::SowWheat, context(0), &mut world)
        .unwrap();
    assert_eq!(result.planted, 1);
    assert_eq!(world.attempts, vec![([0, 0, 0], Crop::Wheat)]);
}

#[test]
fn exact_radius_is_inclusive_on_all_six_axes() {
    for axis in 0..3 {
        for sign in [-1, 1] {
            let mut cell = [0, 1, 0];
            cell[axis] += sign * 4;
            let soil = [cell[0], cell[1] - 1, cell[2]];
            let mut world = TestWorld::default();
            world.soil(soil);
            let result = cast_at(context(0).origin, &mut world).unwrap();
            assert_eq!(result.planted, 1, "axis={axis}, sign={sign}");
            assert_eq!(world.planted[0].0, soil);
        }
    }
}

#[test]
fn infinitesimally_outside_boundary_is_excluded_and_inside_is_included() {
    for (origin_x, expected) in [(0.5, true), (0.5 - 1e-10, false), (0.5 + 1e-10, true)] {
        let mut world = TestWorld::default();
        world.soil([4, 0, 0]);
        let result = cast_at([origin_x, 1.5, 0.5], &mut world);
        assert_eq!(result.is_ok(), expected);
        assert_eq!(world.planted.len(), usize::from(expected));
    }
}

#[test]
fn spherical_radius_excludes_cube_corners_and_distant_vertical_cells() {
    let mut world = TestWorld::default();
    for soil in [[4, 0, 4], [3, 0, 3], [0, 5, 0], [0, -5, 0], [5, 0, 0]] {
        world.soil(soil);
    }
    assert_eq!(
        cast_at(context(0).origin, &mut world),
        Err(Refusal::NoEligibleTargets)
    );
    assert!(world.attempts.is_empty());
}

#[test]
fn distance_uses_crop_cell_center_not_soil_center_or_integer_corner() {
    let mut world = TestWorld::default();
    world.soil([0, -4, 0]); // crop center y=-2.5; soil center y=-3.5
    assert!(cast_at([0.5, 1.5, 0.5], &mut world).is_ok());
    let mut world = TestWorld::default();
    world.soil([4, 0, 0]); // soil integer corner is within 4; crop center is not
    assert_eq!(
        cast_at([0.0, 1.5, 0.5], &mut world),
        Err(Refusal::NoEligibleTargets)
    );
}

#[test]
fn negative_and_fractional_origins_are_not_truncated_or_floored() {
    let mut world = TestWorld::default();
    world.soil([3, 0, 0]);
    world.soil([-5, 0, 0]);
    let result = cast_at([-0.75, 1.5, 0.5], &mut world).unwrap();
    assert_eq!(result.planted, 1);
    assert_eq!(world.planted[0].0, [-5, 0, 0]);
}

#[test]
fn nearest_first_then_lexicographic_xyz_tie_order_is_deterministic() {
    let targets = [
        [0, 0, 0],
        [-1, 0, 0],
        [0, 0, -1],
        [0, 0, 1],
        [1, 0, 0],
        [0, 2, 0],
        [0, -2, 0],
    ];
    let expected = vec![
        ([0, 0, 0], Crop::Wheat),
        ([-1, 0, 0], Crop::Wheat),
        ([0, 0, -1], Crop::Wheat),
        ([0, 0, 1], Crop::Wheat),
        ([1, 0, 0], Crop::Wheat),
        ([0, -2, 0], Crop::Wheat),
        ([0, 2, 0], Crop::Wheat),
    ];
    for reverse in [false, true] {
        let mut order = targets.to_vec();
        if reverse {
            order.reverse();
        }
        let mut world = TestWorld::default();
        for soil in order {
            world.soil(soil);
        }
        cast_at(context(0).origin, &mut world).unwrap();
        assert_eq!(world.planted, expected);
    }
}

#[test]
fn tied_targets_use_y_before_z_when_x_is_equal() {
    let mut world = TestWorld::default();
    for soil in [[0, -2, 0], [0, 2, 0], [0, 0, -2], [0, 0, 2]] {
        world.soil(soil);
    }
    cast_at(context(0).origin, &mut world).unwrap();
    let actual: Vec<_> = world.planted.iter().map(|(soil, _)| *soil).collect();
    assert_eq!(actual, [[0, -2, 0], [0, 0, -2], [0, 0, 2], [0, 2, 0]]);
}

#[test]
fn cap_selects_exact_nearest_prefix_not_scan_or_insertion_order() {
    let mut expected = Vec::new();
    for x in -4..=4 {
        for z in -4..=4 {
            if x * x + z * z <= 16 {
                expected.push([x, 0, z]);
            }
        }
    }
    expected.sort_by_key(|soil| (soil[0] * soil[0] + soil[2] * soil[2], *soil));
    expected.truncate(12);
    let mut world = TestWorld::flat();
    PlayerState::default()
        .cast(Skill::SowPumpkins, context(0), &mut world)
        .unwrap();
    let actual: Vec<_> = world.planted.iter().map(|(soil, _)| *soil).collect();
    assert_eq!(actual, expected);
}

#[test]
fn i32_coordinate_edges_clip_safely_and_still_allow_representable_plants() {
    for x in [i32::MIN, i32::MAX] {
        for z in [i32::MIN, i32::MAX] {
            for crop_y in [i32::MIN + 1, i32::MAX] {
                let mut world = TestWorld::default();
                let soil = [x, crop_y - 1, z];
                world.soil(soil);
                let result = cast_at(
                    [f64::from(x) + 0.5, f64::from(crop_y) + 0.5, f64::from(z) + 0.5],
                    &mut world,
                )
                .unwrap();
                assert_eq!(result.planted, 1);
                assert_eq!(world.planted[0].0, soil);
            }
        }
    }
}

#[test]
fn exact_minimum_origin_is_valid_but_unrepresentable_soil_is_never_queried() {
    let min = i32::MIN;
    let mut world = TestWorld::default();
    world.soil([min, min, min]);
    let result = cast_at([f64::from(min); 3], &mut world).unwrap();
    assert_eq!(result.planted, 1);
    assert_eq!(world.planted[0].0, [min; 3]);
}

#[test]
fn farmland_at_maximum_y_cannot_overflow_into_a_crop() {
    let mut world = TestWorld::default();
    world.soil([0, i32::MAX, 0]);
    assert_eq!(
        cast_at([0.5, f64::from(i32::MAX) + 0.5, 0.5], &mut world),
        Err(Refusal::NoEligibleTargets)
    );
    assert!(world.attempts.is_empty());
}

#[test]
fn scan_bounds_are_at_most_nine_per_axis_even_at_extreme_origins() {
    for value in [
        f64::from(i32::MIN),
        f64::from(i32::MIN) + 0.5,
        -1000.75,
        -0.5,
        -0.0,
        0.0,
        0.5,
        1000.75,
        f64::from(i32::MAX) + 0.5,
    ] {
        let bounds = scan_bounds([value; 3]).unwrap();
        for (axis, (low, high)) in bounds.into_iter().enumerate() {
            assert!(low <= high);
            assert!(i64::from(high) - i64::from(low) < 9);
            if axis == 1 {
                assert!(low > i32::MIN);
            }
        }
    }
}

#[test]
fn scan_world_reads_are_bounded_even_when_all_writes_fail() {
    let mut world = TestWorld::flat();
    world.failures.extend(world.blocks.keys().copied());
    let _ = cast_at(context(0).origin, &mut world);
    // Initial eligibility (2), revalidation (2), fake host revalidation (2).
    assert!(world.reads.get() <= 729 * 6);
    assert!(world.attempts.len() <= 729);
}

#[test]
fn cooldown_at_last_representable_deadline_does_not_wrap() {
    let mut world = TestWorld::flat();
    let mut state = PlayerState::default();
    let result = state
        .cast(Skill::SowWheat, context(u64::MAX - 40), &mut world)
        .unwrap();
    assert_eq!(result.ready_at, u64::MAX);
    world.reset_observations();
    assert_eq!(
        state.cast(Skill::SowWheat, context(u64::MAX - 1), &mut world),
        Err(Refusal::CoolingDown { ready_at: u64::MAX })
    );
    assert_eq!(
        state.cast(Skill::SowWheat, context(u64::MAX), &mut world),
        Err(Refusal::CooldownOverflow)
    );
    assert_eq!(state.ready_at, [u64::MAX, 0, 0]);
    world.assert_untouched();
}

#[test]
fn cooldown_overflow_refuses_every_invalid_timestamp_before_world_access() {
    for now_tick in (u64::MAX - 39)..=u64::MAX {
        let mut state = PlayerState::default();
        let mut world = TestWorld::flat();
        assert_eq!(
            state.cast(Skill::SowWheat, context(now_tick), &mut world),
            Err(Refusal::CooldownOverflow)
        );
        world.assert_untouched();
        assert_eq!(state, PlayerState::default());
    }
}

#[test]
fn fractional_origins_match_independent_exhaustive_geometry_oracle() {
    // Compare a generously sized flat field against a direct geometric oracle.
    // This covers positive/negative fractions, vertical offsets, ties and caps.
    for x in [-1.75, -0.5, 0.0, 0.25, 0.5, 1.75] {
        for y in [-2.5, 0.0, 1.5, 3.75, 5.5] {
            for z in [-1.25, 0.0, 0.5, 1.25] {
                let origin = [x, y, z];
                let mut expected = Vec::new();
                for sx in -6..=6 {
                    for sz in -6..=6 {
                        let distance = (f64::from(sx) + 0.5 - x).powi(2)
                            + (1.5_f64 - y).powi(2)
                            + (f64::from(sz) + 0.5 - z).powi(2);
                        if distance <= 16.0 {
                            expected.push((distance, [sx, 0, sz]));
                        }
                    }
                }
                expected.sort_by(|a, b| a.0.total_cmp(&b.0).then(a.1.cmp(&b.1)));
                expected.truncate(16);
                let expected: Vec<_> = expected.into_iter().map(|(_, soil)| soil).collect();
                let mut world = TestWorld::flat();
                let result = cast_at(origin, &mut world);
                assert_eq!(result.is_ok(), !expected.is_empty(), "origin={origin:?}");
                let actual: Vec<_> = world.planted.iter().map(|(soil, _)| *soil).collect();
                assert_eq!(actual, expected, "origin={origin:?}");
            }
        }
    }
}
