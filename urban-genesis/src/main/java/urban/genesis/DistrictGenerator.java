package urban.genesis;

import java.util.Random;
import static urban.genesis.CityPlanner.Use.*;

final class DistrictGenerator {
    private static final CityPlanner.Use[][] CORE = {
        {VILLA, SCHOOL, FACTORY, PARKING},
        {CLASSIC, LIBRARY, GLASS, TWIN},
        {ROW, PARK, PLAZA, MALL},
        {JAPANESE, STATION, HOTEL, HOSPITAL}
    };
    private static final CityPlanner.Use[] MIXED = {APARTMENTS, CLASSIC, JAPANESE, TERRACE, VILLA, ROW, GLASS};
    private static final CityPlanner.Use[] MODERN = {APARTMENTS, GLASS, TERRACE, VILLA, ROW};
    private static final CityPlanner.Use[] JAPAN = {JAPANESE, JAPANESE, APARTMENTS, VILLA, ROW};
    private static final CityPlanner.Use[] EUROPE = {CLASSIC, CLASSIC, ROW, HOTEL, VILLA};
    private static final CityPlanner.Use[] CYBER = {TWIN, JAPANESE, GLASS, APARTMENTS, TERRACE};

    static CityPlanner.Use choose(CityPlanner.Site site, int x, int z, int cells, Random random) {
        int start = (cells - 4) / 2;
        if (x >= start && x < start + 4 && z >= start && z < start + 4) {
            int col = x - start;
            if ((site.seed() & 1L) != 0) col = 3 - col;
            var use = CORE[z - start][col];
            if (site.style() != CityPlanner.Style.MIXED &&
                (use == VILLA || use == ROW || use == CLASSIC || use == JAPANESE || use == GLASS || use == TWIN))
                return variants(site.style())[random.nextInt(variants(site.style()).length)];
            return use;
        }
        if (random.nextInt(100) < site.options().green()) return PARK;
        if (random.nextInt(100) >= site.options().density()) return PARK;
        return variants(site.style())[random.nextInt(variants(site.style()).length)];
    }

    static CityPlanner.Use[] variants(CityPlanner.Style style) {
        return switch (style) {
            case MIXED -> MIXED;
            case MODERN -> MODERN;
            case JAPANESE -> JAPAN;
            case EUROPEAN -> EUROPE;
            case CYBERPUNK -> CYBER;
        };
    }
}
