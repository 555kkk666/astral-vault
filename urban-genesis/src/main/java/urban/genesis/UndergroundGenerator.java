package urban.genesis;

import net.minecraft.core.Direction;
import net.minecraft.world.level.block.StairBlock;
import static net.minecraft.world.level.block.Blocks.*;

final class UndergroundGenerator {
    static void draw(Draw d, CityPlanner p) {
        int origin = p.site.x(), y = p.site.y();
        int a = origin + p.streetsX[p.streetsX.length / 2 - 1] + 15;
        int b = origin + p.canal - p.canalWidth() - 5;
        if (b - a < 17 || d.x > b || d.x + 15 < a) return;
        int center = p.site.z() + p.streetsZ[p.streetsZ.length / 2];
        int z = center + p.site.options().road() + 3;
        if (d.z > z + 3 || d.z + 15 < center - 3) return;
        d.fill(a, y - 7, center - 4, b, y - 3, center + 4, DEEPSLATE_BRICKS);
        d.fill(a + 1, y - 6, center - 3, b - 1, y - 4, center + 3, AIR);
        for (int x = a + 3; x < b; x += 6) {
            d.set(x, y - 3, center, SEA_LANTERN);
            d.set(x, y - 6, center - 3, x % 2 == 0 ? LIGHT_BLUE_TERRACOTTA : SPRUCE_SLAB);
            d.set(x, y - 7, center + 2, POLISHED_DIORITE);
        }
        d.fill(a + 2, y - 7, center + 3, a + 4, y - 7, z + 1, DEEPSLATE_BRICKS);
        for (int dz = 3; dz <= z - center + 3; dz++) {
            int step = Math.max(-7, dz - (z - center + 2));
            for (int x = a + 2; x <= a + 4; x++) {
                d.set(x, y + step, center + dz, step < 0
                    ? STONE_BRICK_STAIRS.defaultBlockState().setValue(StairBlock.FACING, Direction.SOUTH)
                    : STONE_BRICKS.defaultBlockState());
                for (int height = 1; height <= (step < 0 ? 3 : 2); height++)
                    d.clear(x, y + step + height, center + dz);
            }
            if (step < 0 && center + dz >= z - 2)
                for (int x : new int[]{a + 1, a + 5}) d.set(x, y + 1, center + dz, IRON_BARS);
        }
        d.set(a + 1, y + 2, z + 1, LANTERN);
    }
}
