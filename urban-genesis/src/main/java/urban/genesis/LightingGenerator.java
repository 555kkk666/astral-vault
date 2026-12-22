package urban.genesis;

import static net.minecraft.world.level.block.Blocks.*;

final class LightingGenerator {
    static void ceiling(BuildingGenerator.Frame f, int u, int y, int v, int floor) {
        if (CityPlanner.noise(f.lot().seed() + floor, u, v, 5) > 0) {
            f.set(u, y, v, SHROOMLIGHT);
            f.set(u, y - 1, v, BIRCH_TRAPDOOR);
        }
    }

    static void street(Draw d, int x, int y, int z, boolean alongX) {
        d.set(x, y + 1, z, POLISHED_DEEPSLATE);
        for (int h = 2; h <= 5; h++) d.set(x, y + h, z, DARK_OAK_FENCE);
        int a = x + (alongX ? 1 : 0), b = z + (alongX ? 0 : 1);
        d.set(a, y + 5, b, LANTERN);
        d.set(a, y + 6, b, DEEPSLATE_TILE_SLAB);
    }
}
