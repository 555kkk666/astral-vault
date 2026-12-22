package urban.genesis;

import net.minecraft.world.level.block.LeavesBlock;
import static net.minecraft.world.level.block.Blocks.*;
import static urban.genesis.CityPlanner.Use.*;

final class LandscapeGenerator {
    static void draw(Draw d, CityPlanner.Site site, CityPlanner.Lot lot) {
        int x = site.x() + lot.x(), z = site.z() + lot.z(), y = site.y();
        int a = x + lot.w() / 2, b = z + lot.d() / 2;
        boolean park = lot.use() == PARK, parking = lot.use() == PARKING;
        if (parking) {
            d.fill(x, y, z, x + lot.w() - 1, y, z + lot.d() - 1, GRAY_CONCRETE);
            for (int u = x + 2; u + 2 < x + lot.w(); u += 5) {
                d.fill(u, y, z + 2, u, y, z + 9, WHITE_CONCRETE);
                if ((u - x) % 3 == 0) DecorationGenerator.vehicle(d, u + 1, y, z + 4, false, false);
            }
            for (int u : new int[]{x + 2, x + lot.w() - 3})
                LightingGenerator.street(d, u, y, z + lot.d() - 3, false);
            return;
        }
        d.fill(x, y, z, x + lot.w() - 1, y, z + lot.d() - 1, park ? GRASS_BLOCK : SMOOTH_SANDSTONE);
        d.fill(a - 1, y, z, a + 1, y, z + lot.d() - 1, GRAVEL);
        d.fill(x, y, b - 1, x + lot.w() - 1, y, b + 1, GRAVEL);
        int r = Math.max(3, Math.min(park ? 7 : 5, Math.min(lot.w(), lot.d()) / 2 - 2));
        for (int u = -r; u <= r; u++)
            for (int v = -r; v <= r; v++) {
                int distance = u * u + v * v;
                if (distance > r * r) continue;
                d.set(a + u, y, b + v, distance > (r - 1) * (r - 1) ? POLISHED_DIORITE : WATER);
                d.set(a + u, y - 1, b + v, distance % 5 == 0 ? SEA_LANTERN : PRISMARINE_BRICKS);
            }
        for (int h = 0; h <= 5; h++) d.set(a, y + h, b, h % 2 == 0 ? CHISELED_QUARTZ_BLOCK : QUARTZ_PILLAR);
        d.set(a, y + 6, b, park ? LANTERN : SEA_LANTERN);
        if (!park) {
            int tx = a, tz = z + 3;
            for (int h = 1; h <= 12; h++) {
                int f = h <= 2 ? 2 : 1;
                for (int u = -f; u <= f; u++)
                    for (int v = -f; v <= f; v++)
                        if (Math.abs(u) + Math.abs(v) <= f)
                            d.set(tx + u, y + h, tz + v, h % 4 == 0 ? SEA_LANTERN : WAXED_OXIDIZED_CUT_COPPER);
            }
            d.set(tx, y + 13, tz, LIGHTNING_ROD);
        }
        for (int u : new int[]{x + 4, x + lot.w() - 5}) {
            for (int v : new int[]{z + 5, z + lot.d() - 6}) {
                tree(d, u, y, v, CityPlanner.noise(lot.seed(), u, v, 3));
                d.fill(u - 1, y + 1, v + 3, u + 1, y + 1, v + 3, SPRUCE_SLAB);
                LightingGenerator.street(d, u + 2, y, v + 3, false);
            }
        }
        if (park && lot.w() >= 24 && lot.d() >= 24) {
            int u = x + 4, v = b - 3;
            for (int h = 1; h <= 4; h++)
                for (int du : new int[]{0, 5})
                    for (int dv : new int[]{0, 5}) d.set(u + du, y + h, v + dv, STRIPPED_SPRUCE_LOG);
            d.fill(u - 1, y + 5, v - 1, u + 6, y + 5, v + 6, DARK_PRISMARINE_SLAB);
            d.fill(u, y + 6, v, u + 5, y + 6, v + 5, DARK_PRISMARINE);
            d.set(u + 2, y + 4, v + 2, LANTERN.defaultBlockState().setValue(net.minecraft.world.level.block.LanternBlock.HANGING, true));
        }
    }

    static void tree(Draw d, int x, int y, int z, int style) {
        var trunk = style == 1 ? CHERRY_LOG : style == 2 ? BIRCH_LOG : DARK_OAK_LOG;
        var leaves = (style == 1 ? CHERRY_LEAVES : style == 2 ? BIRCH_LEAVES : DARK_OAK_LEAVES)
            .defaultBlockState().setValue(LeavesBlock.PERSISTENT, true);
        int top = style == 2 ? 7 : 5;
        for (int h = 1; h <= top; h++) d.set(x, y + h, z, trunk);
        for (int h = top - 2; h <= top + 2; h++) {
            int r = h == top + 2 ? 1 : style == 1 && h <= top ? 3 : 2;
            for (int u = -r; u <= r; u++)
                for (int v = -r; v <= r; v++)
                    if (u * u + v * v <= r * r + 1 && (h > top || u != 0 || v != 0))
                        d.set(x + u, y + h, z + v, leaves);
        }
        d.set(x + 1, y + top - 1, z, trunk);
        if (style != 2) d.set(x - 1, y + top, z + 1, trunk);
    }
}
