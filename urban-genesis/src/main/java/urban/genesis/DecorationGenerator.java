package urban.genesis;

import static net.minecraft.world.level.block.Blocks.*;

final class DecorationGenerator {
    static void roadside(Draw d, CityPlanner plan) {
        var site = plan.site;
        int y = site.y();
        for (int j = 0; j < plan.streetsZ.length; j++) {
            int rz = plan.streetsZ[j], z = site.z() + rz, width = plan.roadWidth(j, plan.streetsZ.length);
            if (z + 15 < d.z || z - 15 >= d.z + 16) continue;
            for (int i = 0; i < plan.streetsX.length; i++) {
                int rx = plan.streetsX[i], x = site.x() + rx;
                if (rx == plan.canal || x + 48 < d.x || x - 8 >= d.x + 16) continue;
                int side = plan.roadWidth(i, plan.streetsX.length) + 2;
                int a = x + side, b = z + width + 2;
                d.set(a, y + 1, b, POLISHED_DEEPSLATE);
                d.set(a, y + 2, b, STONE_BRICK_WALL);
                d.set(a, y + 3, b, STONE_BRICK_WALL);
                d.set(a, y + 4, b, GREEN_TERRACOTTA);
                d.set(a, y + 5, b, YELLOW_TERRACOTTA);
                d.set(a, y + 6, b, RED_TERRACOTTA);
                if (i == plan.streetsX.length - 1) continue;
                int put = a + 10;
                if (Math.abs(put - site.x() - plan.canal) <= plan.canalWidth() + 6) continue;
                if ((i + j) % 3 == 0) {
                    int k = z + width + 3;
                    d.fill(put, y + 4, k, put + 6, y + 4, k + 1, WAXED_OXIDIZED_CUT_COPPER);
                    d.fill(put, y + 1, k + 1, put + 6, y + 3, k + 1, LIGHT_BLUE_STAINED_GLASS);
                    d.fill(put + 1, y + 1, k, put + 4, y + 1, k, SPRUCE_SLAB);
                    d.set(put + 5, y + 1, k, GRAY_TERRACOTTA);
                    d.set(put + 5, y + 2, k, CYAN_TERRACOTTA);
                    d.set(put, y + 3, k, LANTERN.defaultBlockState().setValue(net.minecraft.world.level.block.LanternBlock.HANGING, true));
                    vehicle(d, put, y, z - Math.min(3, width - 1), true, j % 2 == 0);
                } else {
                    d.set(put, y, z - 1, POLISHED_BLACKSTONE);
                    d.set(put + 3, y + 1, z + width + 2, RED_NETHER_BRICK_WALL);
                    d.set(put + 5, y + 1, z + width + 2, CAULDRON);
                }
            }
        }
    }

    static void vehicle(Draw d, int x, int y, int z, boolean bus, boolean warm) {
        int end = x + (bus ? 7 : 4);
        d.fill(x, y + 1, z - 1, end, y + 1, z + 1, warm ? RED_TERRACOTTA : CYAN_TERRACOTTA);
        d.fill(x + 1, y + 2, z - 1, end - 1, y + 2, z + 1, GRAY_STAINED_GLASS);
        if (bus) d.fill(x, y + 3, z - 1, end, y + 3, z + 1, SMOOTH_QUARTZ_SLAB);
        for (int a : new int[]{x + 1, end - 1})
            for (int b : new int[]{z - 1, z + 1}) d.set(a, y + 1, b, BLACK_CONCRETE);
        d.set(end, y + 1, z, OCHRE_FROGLIGHT);
    }
}
