package urban.genesis;

import java.util.ArrayList;
import java.util.Comparator;
import java.util.List;
import java.util.Optional;
import net.minecraft.core.BlockPos;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;

final class AutomaticCity {
    record Candidate(CityPlanner.Site site, TerrainAnalyzer.Result terrain) {}
    private record Offset(int x, int z) {}
    private static final int RADIUS = 16;
    private static final List<Offset> SITES = sites();

    private static List<Offset> sites() {
        var result = new ArrayList<Offset>();
        for (int z = -RADIUS; z <= RADIUS; z++)
            for (int x = -RADIUS; x <= RADIUS; x++)
                if (x * x + z * z <= RADIUS * RADIUS) result.add(new Offset(x, z));
        result.sort(Comparator.comparingInt(o -> o.x() * o.x() + o.z() * o.z()));
        return List.copyOf(result);
    }

    static int siteCount() { return SITES.size(); }

    static Optional<Candidate> survey(ServerLevel level, int index, int size, CityPlanner.Options options) {
        var offset = SITES.get(index);
        var spawn = level.getSharedSpawnPos();
        int x = CityCommands.snap(spawn.getX() + offset.x() * size / 2 - size / 2);
        int z = CityCommands.snap(spawn.getZ() + offset.z() * size / 2 - size / 2);
        var border = level.getWorldBorder();
        if (!border.isWithinBounds(new BlockPos(x, 0, z))
                || !border.isWithinBounds(new BlockPos(x + size - 1, 0, z + size - 1))) return Optional.empty();
        var terrain = TerrainAnalyzer.survey(level, x, z, size, options.height());
        if (terrain.spread() > 23 || terrain.wet() > 14) return Optional.empty();
        return Optional.of(new Candidate(new CityPlanner.Site(x, terrain.y(), z, size, level.getSeed(),
                CityPlanner.Style.MIXED, options), terrain));
    }

    static void markNewWorld(ServerLevel level) {
        var data = CityGenerationManager.data(level);
        if (data.site == null && data.autoCandidate < 0) {
            data.autoCandidate = 0;
            data.autoExhausted = false;
            data.setDirty();
        }
    }

    static void tick(ServerLevel level, CityData data) {
        if (data.autoCandidate < 0) return;
        if (!CityConfig.AUTO.get()) {
            data.autoCandidate = -1;
            data.setDirty();
            return;
        }
        int index = data.autoCandidate++;
        data.setDirty();
        int size = CityCommands.snap(CityConfig.AUTO_SIZE.get());
        var found = survey(level, index, size, CityConfig.options());
        if (found.isPresent()) {
            CityGenerationManager.start(level, found.get().site(), true, true);
            var site = found.get().site();
            broadcast(level, "message.urban_genesis.city.started", site.size(),
                    site.x() + site.size() / 2, site.z() + site.size() / 2);
        } else if (data.autoCandidate == siteCount()) {
            data.autoCandidate = -1;
            data.autoExhausted = true;
            data.setDirty();
            UrbanGenesis.LOGGER.info("[Urban Genesis] No suitable site after surveying {} candidates.", siteCount());
            broadcast(level, "message.urban_genesis.city.no_site");
        }
    }

    static void broadcast(ServerLevel level, String key, Object... args) {
        for (var player : level.getServer().getPlayerList().getPlayers())
            player.sendSystemMessage(Component.translatable(key, args));
    }
}
