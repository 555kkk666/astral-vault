package urban.genesis;

import java.util.ArrayList;
import java.util.BitSet;
import java.util.List;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.nbt.ListTag;
import net.minecraft.nbt.Tag;
import net.minecraft.world.level.saveddata.SavedData;

final class CityData extends SavedData {
    CityPlanner.Site site;
    final BitSet completed = new BitSet();
    final BitSet protectedChunks = new BitSet();
    private final List<CityPlanner.Site> cities = new ArrayList<>();
    String state = "idle";
    int active = -1;
    int scanned = 0;
    int autoCandidate = -1;
    boolean automatic;
    boolean skipProtected;
    boolean autoExhausted;
    String issue = "";

    List<CityPlanner.Site> cities() {
        return List.copyOf(cities);
    }

    void recordCompletedCity() {
        cities.removeIf(old -> old.x() == site.x() && old.z() == site.z() && old.size() == site.size());
        cities.add(site);
        setDirty();
    }

    static CityData read(CompoundTag tag) {
        var result = new CityData();
        if (tag.contains("autoCandidate")) result.autoCandidate = tag.getInt("autoCandidate");
        var catalog = tag.getList("cities", Tag.TAG_COMPOUND);
        for (int i = 0; i < catalog.size(); i++) result.cities.add(readSite(catalog.getCompound(i)));
        result.autoExhausted = tag.contains("autoExhausted") ? tag.getBoolean("autoExhausted")
                : tag.contains("autoCandidate") && result.autoCandidate < 0 && !tag.contains("site");
        if (!tag.contains("site")) return result;
        result.site = readSite(tag.getCompound("site"));
        result.completed.or(BitSet.valueOf(tag.getLongArray("completed")));
        result.protectedChunks.or(BitSet.valueOf(tag.getLongArray("protectedChunks")));
        result.state = tag.getString("state");
        result.active = tag.getInt("active");
        result.issue = tag.getString("issue");
        result.automatic = tag.getBoolean("automatic");
        result.skipProtected = tag.contains("skipProtected") ? tag.getBoolean("skipProtected") : result.automatic;
        // Older worlds retained only their most recent task.
        if (result.state.equals("complete") && !tag.contains("cities")) result.recordCompletedCity();
        return result;
    }

    private static CityPlanner.Site readSite(CompoundTag t) {
        var o = new CityPlanner.Options(t.getInt("density"), t.getInt("height"), t.getInt("interior"),
                t.getInt("road"), t.getInt("green"));
        return new CityPlanner.Site(t.getInt("x"), t.getInt("y"), t.getInt("z"), t.getInt("size"),
                t.getLong("seed"), CityPlanner.Style.valueOf(t.getString("style")), o);
    }

    private static CompoundTag writeSite(CityPlanner.Site site) {
        var t = new CompoundTag();
        t.putInt("x", site.x()); t.putInt("y", site.y()); t.putInt("z", site.z());
        t.putInt("size", site.size()); t.putLong("seed", site.seed());
        t.putString("style", site.style().name());
        t.putInt("density", site.options().density()); t.putInt("height", site.options().height());
        t.putInt("interior", site.options().interior()); t.putInt("road", site.options().road());
        t.putInt("green", site.options().green());
        return t;
    }

    @Override
    public CompoundTag save(CompoundTag tag) {
        tag.putInt("autoCandidate", autoCandidate);
        tag.putBoolean("autoExhausted", autoExhausted);
        var catalog = new ListTag();
        for (var city : cities) catalog.add(writeSite(city));
        tag.put("cities", catalog);
        if (site == null) return tag;
        tag.put("site", writeSite(site));
        tag.putString("state", state);
        tag.putInt("active", active);
        tag.putLongArray("completed", completed.toLongArray());
        tag.putLongArray("protectedChunks", protectedChunks.toLongArray());
        tag.putString("issue", issue);
        tag.putBoolean("automatic", automatic);
        tag.putBoolean("skipProtected", skipProtected);
        return tag;
    }
}
