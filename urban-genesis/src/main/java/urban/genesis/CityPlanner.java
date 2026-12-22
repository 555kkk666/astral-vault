package urban.genesis;

import java.util.ArrayList;
import java.util.List;
import java.util.Random;

final class CityPlanner {
    enum Style { MIXED, MODERN, JAPANESE, EUROPEAN, CYBERPUNK }
    enum Use { GLASS, TERRACE, TWIN, APARTMENTS, JAPANESE, CLASSIC, VILLA, ROW,
        MALL, HOTEL, SCHOOL, HOSPITAL, LIBRARY, STATION, FACTORY, LANDMARK,
        PARK, PLAZA, PARKING }

    record Options(int density, int height, int interior, int road, int green) {}
    record Site(int x, int y, int z, int size, long seed, Style style, Options options) {}
    record Lot(int x, int z, int w, int d, boolean north, Use use, int floors, long seed) {}
    record Tile(int x, int z, int w, int d) {
        boolean overlaps(int u, int v, int width, int depth) {
            return x < u + width && u < x + w && z < v + depth && v < z + d;
        }
    }

    final Site site;
    final int[] streetsX;
    final int[] streetsZ;
    final List<Lot> lots = new ArrayList<>();
    final int canal;

    CityPlanner(Site site) {
        this.site = site;
        Random random = new Random(site.seed());
        int cells = site.size() / 64;
        streetsX = avenueCenters(site.size(), cells, random);
        streetsZ = avenueCenters(site.size(), cells, random);
        canal = streetsX[cells / 2];
        for (int row = 0; row < cells; row++) {
            for (int col = 0; col < cells; col++) {
                var plot = ParcelGenerator.between(this, col, row);
                var use = DistrictGenerator.choose(site, col, row, cells, random);
                ParcelGenerator.populate(this, plot, use, random);
            }
        }
        CityValidator.check(this);
    }

    private static int[] avenueCenters(int size, int cells, Random random) {
        int[] result = new int[cells + 1];
        int margin = 11;
        result[0] = margin;
        result[cells] = size - margin - 1;
        for (int i = 1; i < cells; i++)
            result[i] = i * size / cells + random.nextInt(11) - 5;
        return result;
    }

    int canalWidth() { return site.options().road() + 3; }
    int roadWidth(int axisIndex, int length) {
        return axisIndex == length / 2 ? site.options().road() : Math.max(3, site.options().road() - 2);
    }

    static int noise(long seed, int x, int z, int mod) {
        long n = seed ^ (341873128712L * x) ^ (132897987541L * z);
        n = (n ^ (n >>> 30)) * 0xbf58476d1ce4e5b9L;
        n = (n ^ (n >>> 27)) * 0x94d049bb133111ebL;
        return (int) Long.remainderUnsigned(n ^ (n >>> 31), mod);
    }
}
