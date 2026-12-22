package urban.genesis;

import java.util.HashSet;
import java.util.List;

public final class PlannerCheck {
    public static void main(String[] args) {
        int cases = 0;
        for (int size : new int[]{256, 272, 384, 512, 1024, 2048}) {
            for (var style : CityPlanner.Style.values()) {
                for (long seed : new long[]{0, 1, 12345, -12345, Long.MAX_VALUE, Long.MIN_VALUE}) {
                    for (int road : new int[]{4, 7}) {
                        var site = new CityPlanner.Site(-128, -55, -128, size, seed, style,
                            new CityPlanner.Options(85, 14, 2, road, 15));
                        var plan = new CityPlanner(site);
                        var same = new CityPlanner(site);
                        if (!plan.lots.equals(same.lots) || !java.util.Arrays.equals(plan.streetsX, same.streetsX))
                            throw new IllegalStateException("Nondeterministic plan");
                        cases++;
                    }
                }
            }
        }
        var sample = new CityPlanner(new CityPlanner.Site(-128, -55, -128, 256, 12345,
            CityPlanner.Style.MIXED, new CityPlanner.Options(85, 14, 2, 5, 15)));
        var uses = new HashSet<CityPlanner.Use>();
        sample.lots.forEach(lot -> uses.add(lot.use()));
        if (!uses.containsAll(List.of(CityPlanner.Use.PLAZA, CityPlanner.Use.PARK, CityPlanner.Use.HOSPITAL,
            CityPlanner.Use.STATION, CityPlanner.Use.LIBRARY, CityPlanner.Use.TWIN)))
            throw new IllegalStateException("Missing mixed-use city anchors");
        int x = sample.site.x(), y = sample.site.y(), z = sample.site.z();
        int bridge = z + sample.streetsZ[1];
        emit(x + 32, y, bridge + 2, "gray_concrete", "ROAD");
        emit(x + sample.canal + 1, y, bridge + 2, "gray_concrete", "BRIDGE");
        emit(x + sample.canal, y - 2, bridge + 9, "water", "CANAL");
        var lot = sample.lots.stream().filter(l -> l.use() == CityPlanner.Use.LIBRARY).findFirst().orElseThrow();
        int w = lot.w() - 6, d = lot.d() - 6;
        int front = z + lot.z() + 3 + (lot.north() ? 0 : d - 1);
        int stairZ = front + (lot.north() ? d / 2 - 1 : -(d / 2 - 1));
        int entryX = x + lot.x() + 3 + w / 2;
        emit(entryX, y + 1, front, "air", "ENTRY");
        emit(entryX - 2, y + 1, stairZ, "polished_andesite_stairs[facing=east]", "STAIR");
        emit(entryX, y + 4, front + (lot.north() ? -1 : 1), "shroomlight", "LAMP");
        System.err.println("Validated " + cases + " plans and " + uses.size() + " uses in the reference city.");
    }

    private static void emit(int x, int y, int z, String id, String label) {
        System.out.printf("execute if block %d %d %d minecraft:%s run say URBAN_TEST_%s_OK%n", x, y, z, id, label);
    }
}
