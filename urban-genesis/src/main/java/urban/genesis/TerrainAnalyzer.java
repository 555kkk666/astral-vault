package urban.genesis;

import java.util.Arrays;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.level.levelgen.Heightmap;
import static net.minecraft.world.level.block.Blocks.*;

final class TerrainAnalyzer {
    record Result(int y, int spread, int wet) {}

    static Result survey(ServerLevel level, int x, int z, int size, int floors) {
        var source = level.getChunkSource();
        var generator = source.getGenerator();
        var climate = source.randomState();
        int[] heights = new int[49];
        int wet = 0, index = 0;
        for (int a = 0; a < 7; a++)
            for (int b = 0; b < 7; b++) {
                int u = x + a * (size - 1) / 6, v = z + b * (size - 1) / 6;
                int ground = generator.getBaseHeight(u, v, Heightmap.Types.OCEAN_FLOOR_WG, level, climate) - 1;
                int water = generator.getBaseHeight(u, v, Heightmap.Types.WORLD_SURFACE_WG, level, climate) - 1;
                if (water - ground >= 2) wet++;
                heights[index++] = ground;
            }
        Arrays.sort(heights);
        int min = level.getMinBuildHeight() + 9, max = level.getMaxBuildHeight() - (floors * 5 + 14);
        if (max < min) throw new IllegalArgumentException("此维度的高度不足。");
        int y = Math.max(min, Math.min(max, heights[24]));
        return new Result(y, heights[43] - heights[5], wet);
    }

    static void prepare(Draw d, ServerLevel level, CityPlanner.Site site) {
        int y = site.y();
        for (int z = d.z; z < d.z + 16; z++)
            for (int x = d.x; x < d.x + 16; x++) {
                int floor = level.getHeight(Heightmap.Types.OCEAN_FLOOR, x, z) - 1;
                int surface = level.getHeight(Heightmap.Types.WORLD_SURFACE, x, z) - 1;
                int edge = Math.min(Math.min(x - site.x(), site.x() + site.size() - 1 - x),
                                    Math.min(z - site.z(), site.z() + site.size() - 1 - z));
                int base = y;
                if (edge < 3 && edge >= 0) base = Math.max(y - (3 - edge), Math.min(y + (3 - edge), floor));
                if (floor < base)
                    d.fill(x, Math.max(d.low, floor + 1), z, x, base, z, STONE);
                for (int h = base + 1; h <= Math.min(d.high, surface); h++) d.clear(x, h, z);
                d.set(x, base, z, STONE_BRICKS);
            }
    }
}
