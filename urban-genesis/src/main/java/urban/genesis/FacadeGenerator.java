package urban.genesis;

import net.minecraft.core.Direction;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.IronBarsBlock;
import net.minecraft.world.level.block.state.BlockState;
import static net.minecraft.world.level.block.Blocks.*;
import static urban.genesis.CityPlanner.Use.*;

final class FacadeGenerator {
    record Palette(Block body, Block trim, Block band, Block glass, Block floor, Block roof, Block accent) {}

    static Palette palette(CityPlanner.Lot lot, CityPlanner.Style style) {
        boolean variant = (lot.seed() & 4) != 0;
        if (style == CityPlanner.Style.CYBERPUNK && (lot.use() == CityPlanner.Use.GLASS || lot.use() == TWIN
                || lot.use() == APARTMENTS || lot.use() == TERRACE))
            return new Palette(BLACK_CONCRETE, DEEPSLATE_TILES, POLISHED_BLACKSTONE,
                    variant ? MAGENTA_STAINED_GLASS : CYAN_STAINED_GLASS, POLISHED_DEEPSLATE,
                    DEEPSLATE_TILES, variant ? MAGENTA_CONCRETE : CYAN_CONCRETE);
        return switch (lot.use()) {
            case CLASSIC, LIBRARY -> new Palette(variant ? BRICKS : SMOOTH_SANDSTONE, POLISHED_DIORITE, STONE_BRICKS,
                BROWN_STAINED_GLASS_PANE, DARK_OAK_PLANKS, WAXED_OXIDIZED_CUT_COPPER, POLISHED_GRANITE);
            case JAPANESE -> new Palette(WHITE_TERRACOTTA, STRIPPED_DARK_OAK_LOG, SPRUCE_PLANKS,
                WHITE_STAINED_GLASS_PANE, BIRCH_PLANKS, DEEPSLATE_TILES, RED_TERRACOTTA);
            case VILLA, ROW, SCHOOL -> new Palette(variant ? PACKED_MUD : WHITE_TERRACOTTA, STRIPPED_SPRUCE_LOG,
                MUD_BRICKS, BROWN_STAINED_GLASS_PANE, SPRUCE_PLANKS, DARK_PRISMARINE, YELLOW_TERRACOTTA);
            case FACTORY, STATION -> new Palette(BRICKS, POLISHED_ANDESITE, DEEPSLATE_BRICKS,
                GRAY_STAINED_GLASS_PANE, SMOOTH_STONE, WAXED_WEATHERED_CUT_COPPER, ORANGE_TERRACOTTA);
            case HOSPITAL, MALL -> new Palette(SMOOTH_QUARTZ, WHITE_CONCRETE, LIGHT_GRAY_CONCRETE,
                LIGHT_BLUE_STAINED_GLASS, SMOOTH_STONE, POLISHED_ANDESITE, CYAN_TERRACOTTA);
            default -> new Palette(variant ? GRAY_CONCRETE : SMOOTH_QUARTZ, variant ? DEEPSLATE_TILES : QUARTZ_PILLAR,
                POLISHED_ANDESITE, variant ? CYAN_STAINED_GLASS : LIGHT_BLUE_STAINED_GLASS,
                POLISHED_DIORITE, DEEPSLATE_TILES, variant ? CYAN_CONCRETE : WAXED_OXIDIZED_CUT_COPPER);
        };
    }

    static void wall(BuildingGenerator.Frame f, BuildingGenerator.Shape s, Palette p, int u, int v, int floor) {
        int y = floor * 5;
        int at = !s.has(u, v - 1) || !s.has(u, v + 1) ? u : v;
        boolean end = (!s.has(u - 1, v) || !s.has(u + 1, v)) && (!s.has(u, v - 1) || !s.has(u, v + 1));
        int period = f.lot().use() == JAPANESE ? 4 : 5;
        int bay = Math.floorMod(at + (int)(f.lot().seed() & 1), period);
        boolean pier = end || bay == 0;
        boolean runsEastWest = !s.has(u, v - 1) || !s.has(u, v + 1);
        BlockState glass = p.glass().defaultBlockState();
        if (p.glass() instanceof IronBarsBlock) glass = rails(p.glass(), runsEastWest);
        f.set(u, y + 1, v, pier ? p.trim() : p.band());
        f.set(u, y + 2, v, pier ? p.trim().defaultBlockState() : glass);
        f.set(u, y + 3, v, pier ? p.trim().defaultBlockState() : glass);
        f.set(u, y + 4, v, pier ? p.trim() : p.body());
        if (!pier && (f.lot().use() == CityPlanner.Use.GLASS || f.lot().use() == TWIN)) {
            f.set(u, y + 1, v, glass);
            f.set(u, y + 4, v, glass);
        }
        if (pier && floor % 3 == 0 && f.style() == CityPlanner.Style.CYBERPUNK && runsEastWest && v == s.inset())
            f.set(u, y + 3, v - 1, (u % 2 == 0 ? PEARLESCENT_FROGLIGHT : VERDANT_FROGLIGHT));
        boolean street = v == 0 || v == f.d() - 1;
        if (!street || pier) return;
        int outer = v == 0 ? -1 : v + 1;
        if (f.lot().use() == CLASSIC || f.lot().use() == LIBRARY || f.lot().use() == JAPANESE) {
            f.set(u, y + 1, outer, f.lot().use() == JAPANESE ? SPRUCE_SLAB : STONE_BRICK_SLAB);
            f.set(u, y + 4, outer, f.lot().use() == JAPANESE ? DEEPSLATE_TILE_SLAB : QUARTZ_SLAB);
        }
        if (floor > 0 && (f.lot().use() == APARTMENTS || f.lot().use() == HOTEL) && bay <= 3) {
            f.set(u, y, outer, p.band());
            f.set(u, y + 1, outer, rails(IRON_BARS, true));
            if (bay == 2) { f.clear(u, y + 1, v); f.clear(u, y + 2, v); }
        }
        if (floor > 0 && bay == 3 && CityPlanner.noise(f.lot().seed(), u, floor, 5) == 0)
            f.set(u, y + 1, outer, LIGHT_GRAY_CONCRETE);
    }

    static void entry(BuildingGenerator.Frame f, Palette p) {
        int center = f.w() / 2;
        for (int u = center - 1; u <= center + 1; u++) {
            f.clear(u, 1, 0);
            f.clear(u, 2, 0);
            f.clear(u, 3, 0);
            f.set(u, 0, -1, p.floor());
        }
        for (int u = center - 3; u <= center + 3; u++) {
            f.set(u, 4, -1, u == center ? SHROOMLIGHT : p.accent());
            f.set(u, 4, -2, p.band());
            f.set(u, 5, -1, p.accent());
        }
        for (int u : new int[]{center - 3, center + 3})
            for (int h = 1; h < 4; h++) f.set(u, h, -2, p.trim());
        if (f.lot().use() == JAPANESE || f.lot().use() == MALL) {
            for (int u = center - 3; u <= center + 3; u++)
                f.set(u, 5, -2, u % 2 == 0 ? p.accent() : p.trim());
        }
    }

    static void roof(BuildingGenerator.Frame f, BuildingGenerator.Shape s, Palette p, int u, int v) {
        int h = s.floors() * 5;
        f.set(u, h, v, p.roof());
        if (s.edge(u, v)) f.set(u, h + 1, v, p.band());
        if (f.lot().use() == JAPANESE || f.lot().use() == VILLA || f.lot().use() == ROW ||
                f.lot().use() == CLASSIC || f.lot().use() == LIBRARY || f.lot().use() == STATION) {
            int rise = Math.min(Math.min(v, f.d() - 1 - v), 5);
            var stair = f.lot().use() == CLASSIC || f.lot().use() == LIBRARY || f.lot().use() == STATION
                    ? WAXED_OXIDIZED_CUT_COPPER_STAIRS : DEEPSLATE_TILE_STAIRS;
            if (rise < 5) f.stairs(u, h + rise + 1, v, stair, v < f.d() / 2 ? Direction.SOUTH : Direction.NORTH);
            else f.set(u, h + 5, v, p.roof());
            if ((u == 0 || u == f.w() - 1) && rise < 5)
                for (int i = 1; i <= rise; i++) f.set(u, h + i, v, p.body());
        }
    }

    static void roofEquipment(BuildingGenerator.Frame f, Palette p) {
        int y = f.lot().floors() * 5;
        int a = f.w() / 2, b = f.d() / 2;
        if (f.lot().use() == CityPlanner.Use.GLASS || f.lot().use() == TWIN || f.lot().use() == LANDMARK) {
            for (int h = 1; h <= 10; h++) {
                int r = h <= 3 ? 3 : h <= 6 ? 2 : h <= 8 ? 1 : 0;
                for (int u = -r; u <= r; u++)
                    for (int v = -r; v <= r; v++)
                        if (Math.abs(u) == r || Math.abs(v) == r)
                            f.set(a + u, y + h, b + v, h % 3 == 0 ? SEA_LANTERN : p.trim());
            }
            f.set(a, y + 11, b, LIGHTNING_ROD);
        } else if (f.lot().use() == APARTMENTS || f.lot().use() == HOSPITAL || f.lot().use() == HOTEL) {
            for (int u = a - 2; u <= a + 2; u++)
                for (int v = b - 2; v <= b + 2; v++) {
                    f.set(u, y + 1, v, IRON_BARS);
                    f.set(u, y + 2, v, p.band());
                    f.set(u, y + 3, v, WEATHERED_COPPER);
                }
            f.set(a, y + 4, b, LIGHTNING_ROD);
        }
    }

    static BlockState rails(Block block, boolean eastWest) {
        return block.defaultBlockState()
            .setValue(IronBarsBlock.EAST, eastWest).setValue(IronBarsBlock.WEST, eastWest)
            .setValue(IronBarsBlock.NORTH, !eastWest).setValue(IronBarsBlock.SOUTH, !eastWest);
    }

    static void terrace(BuildingGenerator.Frame f, BuildingGenerator.Shape s, Palette p, int u, int v) {
        int y = (s.floor() + 1) * 5;
        f.set(u, y, v, p.floor());
        if (s.edge(u, v)) f.set(u, y + 1, v, p.band());
        if (!s.edge(u, v) && u % 5 == 2 && v % 5 == 2) {
            f.set(u, y + 1, v, MUD_BRICK_SLAB);
            f.set(u, y + 2, v, AZALEA);
        }
    }
}
