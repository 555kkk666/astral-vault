package urban.genesis;

import static net.minecraft.world.level.block.Blocks.*;

final class RoadGenerator {
    record Axis(int delta, int width, int index) {
        boolean road() { return Math.abs(delta) <= width; }
        boolean walk() { return Math.abs(delta) <= width + 3; }
    }

    static Axis nearest(int value, int[] streets, CityPlanner plan) {
        int i = java.util.Arrays.binarySearch(streets, value);
        if (i < 0) {
            i = -i - 1;
            if (i == streets.length || i > 0 && value - streets[i - 1] < streets[i] - value) i--;
        }
        return new Axis(value - streets[i], plan.roadWidth(i, streets.length), i);
    }

    static void draw(Draw d, CityPlanner plan) {
        var site = plan.site;
        int y = site.y();
        for (int z = d.z; z < d.z + 16; z++) {
            int rz = z - site.z();
            var b = nearest(rz, plan.streetsZ, plan);
            for (int x = d.x; x < d.x + 16; x++) {
                int rx = x - site.x();
                var a = nearest(rx, plan.streetsX, plan);
                int water = Math.abs(rx - plan.canal);
                boolean bridge = water <= plan.canalWidth() + 1 && b.walk();
                if (water <= plan.canalWidth() && !bridge) {
                    d.set(x, y - 4, z, PRISMARINE_BRICKS);
                    d.set(x, y - 3, z, WATER);
                    d.set(x, y - 2, z, WATER);
                    d.clear(x, y - 1, z);
                    d.clear(x, y, z);
                    if (water == plan.canalWidth()) {
                        d.set(x, y - 3, z, STONE_BRICKS);
                        d.set(x, y - 2, z, CHISELED_STONE_BRICKS);
                    }
                    continue;
                }
                if (water <= plan.canalWidth() && bridge) {
                    d.set(x, y - 4, z, PRISMARINE_BRICKS);
                    d.set(x, y - 3, z, WATER);
                    d.set(x, y - 2, z, WATER);
                    d.set(x, y - 1, z, STONE_BRICKS);
                    if (Math.abs(b.delta()) == b.width() + 3) {
                        d.set(x, y + 1, z, POLISHED_DEEPSLATE_WALL);
                        if (rx % 8 == 0) d.set(x, y + 2, z, LANTERN);
                    }
                }
                boolean northSouth = plan.streetsX[a.index()] != plan.canal;
                boolean banks = water == plan.canalWidth() + 1 || water == plan.canalWidth() + 2;
                boolean asphalt = b.road() || northSouth && a.road();
                boolean sidewalk = b.walk() || northSouth && a.walk() || banks;
                if (asphalt) {
                    boolean crossing = northSouth && (b.road() && Math.abs(a.delta()) == a.width() + 1 && rz % 2 == 0
                        || a.road() && Math.abs(b.delta()) == b.width() + 1 && rx % 2 == 0);
                    boolean center = !a.walk() && b.delta() == 0 && rx % 7 < 4
                        || !b.walk() && northSouth && a.delta() == 0 && rz % 7 < 4;
                    d.set(x, y, z, crossing ? WHITE_CONCRETE : center ? YELLOW_CONCRETE
                        : (rx + 3 * rz) % 19 == 0 ? GRAY_CONCRETE_POWDER : GRAY_CONCRETE);
                } else if (sidewalk) {
                    d.set(x, y, z, banks ? POLISHED_GRANITE : (rx + rz) % 5 == 0 ? ANDESITE : SMOOTH_STONE);
                    if (!bridge && (Math.abs(b.delta()) == b.width() + 3 && rx % 19 == 7 && !a.walk()
                        || northSouth && Math.abs(a.delta()) == a.width() + 3 && rz % 19 == 7 && !b.walk()))
                        LightingGenerator.street(d, x, y, z, !b.walk());
                    if (water == plan.canalWidth() + 1 && !bridge)
                        d.set(x, y + 1, z, FacadeGenerator.rails(IRON_BARS, false));
                } else {
                    d.set(x, y, z, (rx + rz) % 9 == 0 ? POLISHED_ANDESITE : STONE_BRICKS);
                }
            }
        }
        DecorationGenerator.roadside(d, plan);
    }
}
