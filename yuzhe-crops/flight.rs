// A server-authorized native buff on the owning Horizon client. The engine's
// generic entity velocity setter does not mutate players: their movement is
// predicted in the window and sent to the integrated/LAN server.
//
// One window runs per process. Only client hooks access CLIENT; server games
// authorize casts by a targeted play packet, never by sharing this mutex.
use std::sync::Mutex;

use horizon_client::mod_api::ClientboundPlayPacket;
use yuzhe_crop_skills_engine::flight::{Endurance, WingImpulse};

const CHANNEL: &str = "yuzhe:dragon_endurance_v1";
const IMPULSE_CHANNEL: &str = "yuzhe:dragon_impulse_v1";
const START: &[u8] = &[1];
#[derive(Default)]
struct FlightState {
    endurance: Option<Endurance>,
    impulse: Option<(WingImpulse, u64)>,
}
static CLIENT: Mutex<FlightState> = Mutex::new(FlightState { endurance: None, impulse: None });

pub(super) fn grant(game: &mut super::Game<'_>, uuid: u128) -> Result<(), String> {
    game.native_send_custom_payload_to_player(uuid, CHANNEL, START)
        .map_err(|why| format!("[愚者 Rust] 龙翼耐力未施放：{why}"))
}

pub(super) fn grant_impulse(game: &mut super::Game<'_>, uuid: u128, kind: WingImpulse) -> Result<(), String> {
    let id = match kind { WingImpulse::Burst => 1, WingImpulse::Dive => 2 };
    game.native_send_custom_payload_to_player(uuid, IMPULSE_CHANNEL, &[id])
        .map_err(|why| format!("[愚者 Rust] 龙翼技能未施放：{why}"))
}

pub(super) fn packet(game: &mut super::Game<'_>, packet: &ClientboundPlayPacket) {
    if !game.native_window() || game.remote.is_none() || !game.native_on("yuzhe_crop_skills") {
        return;
    }
    if let ClientboundPlayPacket::CustomPayload(payload) = packet {
        let Ok(mut state) = CLIENT.lock() else { return; };
        match (payload.channel.as_str(), payload.data.as_slice()) {
            (CHANNEL, START) => state.endurance = Some(Endurance::start()),
            (IMPULSE_CHANNEL, [1]) => state.impulse = Some((WingImpulse::Burst, WingImpulse::FRAME)),
            (IMPULSE_CHANNEL, [2]) => state.impulse = Some((WingImpulse::Dive, WingImpulse::FRAME)),
            _ => {}
        }
    }
}

pub(super) fn reset() {
    if let Ok(mut state) = CLIENT.lock() {
        *state = FlightState::default();
    }
}

pub(super) fn tick(game: &mut super::Game<'_>) {
    // native_tick is also called by the server thread. It must neither advance
    // the window's timer nor apply the same push a second time.
    if !game.native_window() {
        return;
    }
    if game.remote.is_none() || !game.native_on("yuzhe_crop_skills") {
        reset();
        return;
    }
    let Ok(mut state) = CLIENT.lock() else { return; };
    let Some(player) = game.player.as_mut() else {
        *state = FlightState::default();
        return;
    };
    let alive = player.health.health() > 0.0;
    // tick_remote_level already advanced the clock for this frame. Read its
    // decision without consuming a second frozen-world step.
    let running = !game.pause && game.clock.runs_normally();
    let mut starting = false;
    let mut ended = false;
    if let Some(buff) = state.endurance.as_mut() {
        starting = buff.starting() && alive && running;
        let push = buff.tick(running, alive, player.fall_flying, player.yaw, player.pitch);
        player.velocity.x += push[0];
        player.velocity.y += push[1];
        player.velocity.z += push[2];
        ended = buff.remaining() == 0;
        if ended { state.endurance = None; }
    }
    if !alive || !player.fall_flying {
        state.impulse = None;
    } else if running && let Some((kind, ticks)) = state.impulse.as_mut() {
        *ticks -= 1;
        if *ticks == 0 {
            let [x, y, z] = kind.velocity(
                [player.velocity.x, player.velocity.y, player.velocity.z],
                player.yaw,
                player.pitch,
            );
            player.velocity = horizon_core::geometry::Vec3::new(x, y, z);
            state.impulse = None;
        }
    }
    drop(state);
    if starting {
        game.native_chat("[愚者 Rust] 龙翼耐力已生效：15 秒内，鞘翅滑翔时沿视线持续助推。");
    }
    if ended {
        game.native_chat("[愚者 Rust] 龙翼耐力已结束。");
    }
}
