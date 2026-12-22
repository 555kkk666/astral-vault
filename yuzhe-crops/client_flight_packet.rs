fn hook(game: &mut crate::game::Game<'_>, packet: &horizon_client::mod_api::ClientboundPlayPacket) {
    crate::game::yuzhe_flight::packet(game, packet);
}
