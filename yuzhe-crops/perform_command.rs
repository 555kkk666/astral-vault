fn hook(game: &mut crate::game::Game<'_>, player: &horizon_client::mod_api::NativeServerPlayer, command: &str, ran: &mut bool) {
    crate::game::yuzhe_crop_runtime::perform(game, player, command, ran);
}
