package urban.genesis;

final class CityValidator {
    static void check(CityPlanner plan) {
        int size = plan.site.size();
        var lots = plan.lots;
        for (int i = 0; i < lots.size(); i++) {
            var a = lots.get(i);
            if (a.x() < 0 || a.z() < 0 || a.x() + a.w() > size || a.z() + a.d() > size
                    || a.w() < 9 || a.d() < 9)
                throw new IllegalArgumentException("Invalid city parcel " + a);
            for (int j = 0; j < i; j++) {
                var b = lots.get(j);
                if (new CityPlanner.Tile(a.x(), a.z(), a.w(), a.d()).overlaps(b.x(), b.z(), b.w(), b.d()))
                    throw new IllegalArgumentException("Overlapping city parcels");
            }
        }
    }
}
