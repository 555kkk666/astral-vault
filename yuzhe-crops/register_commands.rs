fn hook(game: &mut crate::game::Game<'_>, commands: &mut Vec<horizon_client::mod_api::NativeCommand>) {
    crate::game::yuzhe_crop_runtime::register(game, commands);
}
