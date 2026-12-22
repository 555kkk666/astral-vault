package urban.genesis;

import java.util.Random;
import static urban.genesis.CityPlanner.Use.*;

final class ParcelGenerator {
    static CityPlanner.Tile between(CityPlanner plan, int col, int row) {
        int[] xs = plan.streetsX;
        int[] zs = plan.streetsZ;
        int left = xs[col] + reserve(plan, xs, col);
        int right = xs[col + 1] - reserve(plan, xs, col + 1);
        int top = zs[row] + reserve(plan, zs, row);
        int bottom = zs[row + 1] - reserve(plan, zs, row + 1);
        return new CityPlanner.Tile(left, top, right - left + 1, bottom - top + 1);
    }

    private static int reserve(CityPlanner plan, int[] axis, int i) {
        if (axis == plan.streetsX && axis[i] == plan.canal)
            return plan.canalWidth() + 5;
        return plan.roadWidth(i, axis.length) + 5;
    }

    static void populate(CityPlanner plan, CityPlanner.Tile tile, CityPlanner.Use use, Random random) {
        int w = tile.w(), d = tile.d();
        if (use == PARK || use == PLAZA || use == PARKING) {
            add(plan, tile.x(), tile.z(), w, d, true, use, random);
            return;
        }
        if ((use == VILLA || use == ROW || use == JAPANESE || use == CLASSIC || use == APARTMENTS)
                && w >= 28 && d >= 28) {
            int west = (w - 4) / 2;
            int north = (d - 4) / 2;
            var variants = DistrictGenerator.variants(plan.site.style());
            add(plan, tile.x(), tile.z(), west, north, true, use, random);
            add(plan, tile.x() + west + 4, tile.z(), w - west - 4, north, true, use, random);
            add(plan, tile.x(), tile.z() + north + 4, west, d - north - 4, false, use, random);
            add(plan, tile.x() + west + 4, tile.z() + north + 4, w - west - 4, d - north - 4,
                    false, variants[random.nextInt(variants.length)], random);
            return;
        }
        add(plan, tile.x(), tile.z(), w, d, random.nextBoolean(), use, random);
    }

    private static void add(CityPlanner plan, int x, int z, int w, int d, boolean north,
                            CityPlanner.Use use, Random random) {
        int floors = switch (use) {
            case GLASS, TWIN -> 10 + random.nextInt(7);
            case APARTMENTS, TERRACE, HOTEL, LANDMARK -> 6 + random.nextInt(5);
            case CLASSIC, JAPANESE, HOSPITAL, MALL -> 3 + random.nextInt(2);
            case FACTORY, STATION, LIBRARY, VILLA, ROW, SCHOOL -> 2 + random.nextInt(2);
            default -> 1;
        };
        plan.lots.add(new CityPlanner.Lot(x, z, w, d, north, use, Math.min(floors, plan.site.options().height()), random.nextLong()));
    }
}
