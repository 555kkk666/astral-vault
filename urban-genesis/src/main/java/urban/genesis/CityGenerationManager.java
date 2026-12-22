package urban.genesis;

import java.util.Map;
import java.util.WeakHashMap;
import net.minecraft.core.BlockPos;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.chunk.LevelChunk;

final class CityGenerationManager {
    private static final Map<ServerLevel, Work> WORK = new WeakHashMap<>();

    private static final class Work {
        CityPlanner plan;
        Draw frame;
        int index;
    }

    static CityData data(ServerLevel level) {
        return level.getDataStorage().computeIfAbsent(CityData::read, CityData::new, "urban_genesis");
    }

    static boolean queued(CityData data) {
        return data.state.equals("running") || data.state.equals("paused");
    }

    static void start(ServerLevel level, CityPlanner.Site site, boolean automatic, boolean skipProtected) {
        var data = data(level);
        if (queued(data)) throw new IllegalArgumentException("已有任务。请先结束当前任务。");
        var work = new Work();
        work.plan = new CityPlanner(site);
        WORK.put(level, work);
        data.site = site;
        data.autoCandidate = -1;
        data.automatic = automatic;
        data.skipProtected = skipProtected;
        data.autoExhausted = false;
        data.protectedChunks.clear();
        data.completed.clear();
        data.active = -1;
        data.scanned = 0;
        data.state = "running";
        data.issue = "";
        data.setDirty();
        UrbanGenesis.LOGGER.info("[Urban Genesis] queued {} blocks wide, origin {},{},{} seed {}",
                site.size(), site.x(), site.y(), site.z(), site.seed());
    }

    static void tick(ServerLevel level) {
        var data = data(level);
        if (data.autoCandidate >= 0) {
            try {
                AutomaticCity.tick(level, data);
            } catch (RuntimeException error) {
                data.autoCandidate = -1;
                data.setDirty();
                UrbanGenesis.LOGGER.error("[Urban Genesis] could not survey the new world", error);
            }
        }
        CityCommands.tickSiteSearch(level);
        if (!data.state.equals("running")) return;
        try {
            var work = WORK.computeIfAbsent(level, key -> new Work());
            if (work.plan == null) work.plan = new CityPlanner(data.site);
            if (work.frame == null && !prepare(level, work, data)) return;
            write(level, work, data);
        } catch (RuntimeException error) {
            data.state = "paused";
            data.issue = error.getMessage() == null ? error.getClass().getSimpleName() : error.getMessage();
            data.setDirty();
            UrbanGenesis.LOGGER.error("[Urban Genesis] paused due to generation error", error);
        }
    }

    private static boolean prepare(ServerLevel level, Work work, CityData data) {
        var site = data.site;
        int side = site.size() / 16;
        boolean demand = site.size() > 512;
        int id = data.active;
        if (id < 0) {
            if (demand) {
                for (int n = 0; n < Math.min(96, side * side); n++) {
                    int i = Math.floorMod(data.scanned++, side * side);
                    if (!data.completed.get(i) && loaded(level, site, i, side) != null) { id = i; break; }
                }
            } else id = data.completed.nextClearBit(0);
        }
        if (id < 0 || id >= side * side) return false;
        int x = site.x() + 16 * (id % side), z = site.z() + 16 * (id / side);
        LevelChunk chunk = demand ? loaded(level, site, id, side) : level.getChunk(x >> 4, z >> 4);
        if (chunk == null) {
            // A saved partial chunk may be outside the loaded area during exploration.
            return false;
        }
        if (data.active < 0 && chunk.getBlockEntitiesPos().stream().anyMatch(pos ->
                pos.getY() >= site.y() - 15 && pos.getY() <= site.y() + site.options().height() * 5 + 14)) {
            if (data.skipProtected) {
                data.protectedChunks.set(id);
                finishChunk(level, data, id);
                return false;
            }
            throw new IllegalStateException("区块 " + (x >> 4) + "," + (z >> 4) + " 有方块实体。请检查保护区域。");
        }
        var frame = new Draw(x, z, Math.max(level.getMinBuildHeight() + 1, site.y() - 15),
            Math.min(level.getMaxBuildHeight() - 1, site.y() + site.options().height() * 5 + 14));
        TerrainAnalyzer.prepare(frame, level, site);
        RoadGenerator.draw(frame, work.plan);
        UndergroundGenerator.draw(frame, work.plan);
        var tile = new CityPlanner.Tile(x - site.x(), z - site.z(), 16, 16);
        for (var lot : work.plan.lots) {
            if (!tile.overlaps(lot.x(), lot.z(), lot.w(), lot.d())) continue;
            switch (lot.use()) {
                case PARK, PLAZA, PARKING -> LandscapeGenerator.draw(frame, site, lot);
                default -> BuildingGenerator.draw(frame, site, lot);
            }
        }
        data.active = id;
        data.setDirty();
        work.frame = frame;
        work.index = 0;
        return true;
    }

    private static LevelChunk loaded(ServerLevel level, CityPlanner.Site site, int id, int side) {
        return level.getChunkSource().getChunkNow((site.x() >> 4) + id % side, (site.z() >> 4) + id / side);
    }

    private static void write(ServerLevel level, Work work, CityData data) {
        var frame = work.frame;
        if (data.site.size() > 512 && level.getChunkSource().getChunkNow(frame.x >> 4, frame.z >> 4) == null) return;
        long deadline = System.nanoTime() + CityConfig.BUDGET.get() * 1_000_000L;
        var pos = new BlockPos.MutableBlockPos();
        int max = CityConfig.CHANGES.get();
        for (int changed = 0; work.index < frame.states.length && changed < max; ) {
            if ((work.index & 31) == 0 && System.nanoTime() >= deadline) break;
            int i = work.index++;
            var state = frame.states[i];
            if (state == null) continue;
            pos.set(frame.x + (i & 15), frame.low + (i >> 8), frame.z + ((i >> 4) & 15));
            var existing = level.getBlockState(pos);
            if (existing == state || existing.is(Blocks.BEDROCK)) continue;
            level.setBlock(pos, state, Block.UPDATE_CLIENTS | Block.UPDATE_KNOWN_SHAPE);
            // Source water is placed without immediate propagation into an unfinished neighbor.
            changed++;
        }
        if (work.index < frame.states.length) return;
        work.frame = null;
        finishChunk(level, data, data.active);
    }

    private static void finishChunk(ServerLevel level, CityData data, int id) {
        data.completed.set(id);
        data.active = -1;
        int side = data.site.size() / 16;
        if (data.completed.cardinality() == side * side) {
            data.state = "complete";
            if (data.protectedChunks.cardinality() < side * side) {
                data.recordCompletedCity();
                AutomaticCity.broadcast(level, "message.urban_genesis.city.completed",
                        data.site.x() + data.site.size() / 2, data.site.z() + data.site.size() / 2);
            }
            UrbanGenesis.LOGGER.info("[Urban Genesis] completed {} chunks ({} preserved)", side * side,
                    data.protectedChunks.cardinality());
        }
        data.setDirty();
    }
    static void release(ServerLevel level) { WORK.remove(level); }
}
