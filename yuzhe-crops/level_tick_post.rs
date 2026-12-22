fn hook(game: &mut crate::game::Game<'_>, dimension: &str) {
    crate::game::yuzhe_forms::level_tick(game, dimension);
}
