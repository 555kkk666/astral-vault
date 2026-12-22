//! Dragon's Flight: five intervening ticks, then 300 ticks of glide momentum.
//! The original effect adds look * 0.03 to velocity; it never enables flight.

#[derive(Clone, Copy, Debug, Default, PartialEq, Eq)]
pub struct Endurance {
    delay: u16,
    remaining: u16,
}

impl Endurance {
    pub fn start() -> Self {
        Self { delay: 5, remaining: 300 }
    }

    pub fn starting(&self) -> bool {
        self.delay == 0 && self.remaining == 300
    }

    pub fn remaining(&self) -> u16 {
        self.remaining
    }

    pub fn tick(&mut self, running: bool, alive: bool, gliding: bool, yaw: f32, pitch: f32) -> [f64; 3] {
        if !alive {
            *self = Self::default();
        }
        if !running || self.remaining == 0 {
            return [0.0; 3];
        }
        if self.delay > 0 {
            self.delay -= 1;
            return [0.0; 3];
        }
        self.remaining -= 1;
        if !gliding || !yaw.is_finite() || !pitch.is_finite() {
            return [0.0; 3];
        }
        look_vector(yaw, pitch).map(|v| v * 0.03)
    }
}

pub fn look_vector(yaw: f32, pitch: f32) -> [f64; 3] {
    let yaw = f64::from(yaw).to_radians();
    let pitch = f64::from(pitch).to_radians();
    [-yaw.sin() * pitch.cos(), -pitch.sin(), yaw.cos() * pitch.cos()]
}

fn dot(a: [f64; 3], b: [f64; 3]) -> f64 {
    a.into_iter().zip(b).map(|(a, b)| a * b).sum()
}

#[derive(Clone, Copy, Debug, Eq, PartialEq)]
pub enum WingImpulse {
    Burst,
    Dive,
}

impl WingImpulse {
    pub const FRAME: u64 = 2;

    pub fn velocity(self, current: [f64; 3], yaw: f32, pitch: f32) -> [f64; 3] {
        if !yaw.is_finite() || !pitch.is_finite() || !current.iter().all(|v| v.is_finite()) {
            return current;
        }
        let mut impulse = look_vector(yaw, pitch);
        let scale = match self {
            Self::Burst => 0.85,
            Self::Dive => {
                impulse[1] = impulse[1].min(-0.35);
                dot(impulse, impulse).sqrt().recip()
            }
        };
        let moved = std::array::from_fn(|i| current[i] + scale * impulse[i]);
        let speed = dot(moved, moved).sqrt();
        if speed > 2.4 {
            moved.map(|v| v * (2.4 / speed))
        } else {
            moved
        }
    }
}

pub const DIVE_HIT_FRAME: u64 = 12;

/// The source sweeps the player's body along the view, inflates it, then
/// tests target centers against the ray from the player's eyes.
pub fn in_dive_sweep(
    feet: [f64; 3],
    height: f64,
    eye: [f64; 3],
    look: [f64; 3],
    [min, max]: [[f64; 3]; 2],
    range: f64,
    width: f64,
) -> bool {
    let body_min = [-0.3, 0.0, -0.3];
    let body_max = [0.3, height, 0.3];
    if !(0..3).all(|i| {
        let travel = look[i] * range;
        max[i] > feet[i] + body_min[i] + travel.min(0.0) - width
            && min[i] < feet[i] + body_max[i] + travel.max(0.0) + width
    }) {
        return false;
    }
    let center: [f64; 3] = std::array::from_fn(|i| (min[i] + max[i]) * 0.5 - eye[i]);
    let projected = dot(center, look);
    if projected < -width {
        return false;
    }
    let off_ray = std::array::from_fn(|i| center[i] - look[i] * projected.max(0.0));
    dot(off_ray, off_ray) <= width * width
}

#[cfg(test)]
mod tests {
    use super::*;

    fn close(actual: [f64; 3], expected: [f64; 3]) {
        for (a, b) in actual.into_iter().zip(expected) {
            assert!((a - b).abs() < 1e-8, "{actual:?} != {expected:?}");
        }
    }

    #[test]
    fn wing_burst_adds_to_motion_and_respects_pitch() {
        close(WingImpulse::Burst.velocity([0.2, -0.1, 0.3], 90.0, -30.0),
              [0.2 - 0.85 * 30f64.to_radians().cos(), 0.325, 0.3]);
        close(WingImpulse::Burst.velocity([0.0, 0.0, 2.3], 0.0, 0.0), [0.0, 0.0, 2.4]);
    }

    #[test]
    fn wing_dive_uses_normalized_downward_impulse_even_looking_up() {
        let norm = (0.75_f64 + 0.35 * 0.35).sqrt();
        close(WingImpulse::Dive.velocity([0.0; 3], 0.0, -30.0),
              [0.0, -0.35 / norm, 30f64.to_radians().cos() / norm]);
        close(WingImpulse::Dive.velocity([0.0, -2.0, 0.0], 0.0, 90.0), [0.0, -2.4, 0.0]);
    }

    #[test]
    fn dive_checks_three_dimensional_ray_and_swept_body() {
        fn test(center: [f64; 3]) -> bool {
            let d = 0.2;
            let angle = 45f64.to_radians();
            in_dive_sweep([0.0; 3], 0.6, [0.0, 0.4, 0.0], [0.0, -angle.sin(), angle.cos()],
                [center.map(|x| x - d), center.map(|x| x + d)], 3.0, 1.1)
        }
        assert!(test([0.0, -1.0, 1.4]));
        assert!(!test([0.0, 1.6, 1.4]));
        assert!(!test([0.0, -3.7, 4.1]));
        assert!(!test([1.25, -1.0, 1.4]));
        assert!(!test([0.0, 0.4, -2.0]));
    }

    #[test]
    fn full_glide_gets_exactly_300_pushes_after_the_cast_delay() {
        let mut buff = Endurance::start();
        for _ in 0..5 { close(buff.tick(true, true, true, 0.0, 0.0), [0.0; 3]); }
        assert!(buff.starting());
        let mut gained = [0.0; 3];
        for _ in 0..300 {
            let push = buff.tick(true, true, true, 0.0, 0.0);
            close(push, [0.0, 0.0, 0.03]);
            for i in 0..3 { gained[i] += push[i]; }
        }
        close(gained, [0.0, 0.0, 9.0]);
        assert_eq!(buff.remaining(), 0);
        close(buff.tick(true, true, true, 0.0, 0.0), [0.0; 3]);
    }

    #[test]
    fn ground_cast_waits_for_gliding_but_does_not_extend_the_lifetime() {
        let mut buff = Endurance::start();
        for _ in 0..125 { close(buff.tick(true, true, false, 0.0, 0.0), [0.0; 3]); }
        assert_eq!(buff.remaining(), 180);
        close(buff.tick(true, true, true, 90.0, 0.0), [-0.03, 0.0, 0.0]);
        close(buff.tick(true, true, true, 0.0, -90.0), [0.0, 0.03, 0.0]);
        close(buff.tick(true, true, true, 180.0, 30.0), [0.0, -0.015, -0.03 * 30f64.to_radians().cos()]);
    }

    #[test]
    fn frozen_world_neither_pushes_nor_counts_down() {
        let mut buff = Endurance::start();
        for _ in 0..1000 { close(buff.tick(false, true, true, 0.0, 0.0), [0.0; 3]); }
        assert_eq!(buff, Endurance::start());
        for _ in 0..5 { buff.tick(true, true, true, 0.0, 0.0); }
        for _ in 0..1000 { close(buff.tick(false, true, true, 0.0, 0.0), [0.0; 3]); }
        assert!(buff.starting());
    }

    #[test]
    fn death_cancels_even_in_a_frozen_world_and_never_restarts() {
        let mut buff = Endurance::start();
        close(buff.tick(false, false, false, 0.0, 0.0), [0.0; 3]);
        assert_eq!(buff, Endurance::default());
        for _ in 0..400 { close(buff.tick(true, true, true, 0.0, 0.0), [0.0; 3]); }
    }

    #[test]
    fn recast_refreshes_instead_of_stacking_and_bad_angles_do_not_poison_motion() {
        let mut buff = Endurance::start();
        for _ in 0..100 { buff.tick(true, true, true, 0.0, 0.0); }
        assert_eq!(buff.remaining(), 205);
        buff = Endurance::start();
        for _ in 0..5 { buff.tick(true, true, true, 0.0, 0.0); }
        close(buff.tick(true, true, true, f32::NAN, 0.0), [0.0; 3]);
        close(buff.tick(true, true, true, 0.0, f32::INFINITY), [0.0; 3]);
        close(buff.tick(true, true, true, 0.0, 0.0), [0.0, 0.0, 0.03]);
        assert_eq!(buff.remaining(), 297);
    }
}
