package urban.genesis;

import java.util.HashMap;
import java.util.Locale;
import java.util.Map;
import java.util.WeakHashMap;
import com.mojang.brigadier.arguments.IntegerArgumentType;
import com.mojang.brigadier.arguments.LongArgumentType;
import com.mojang.brigadier.arguments.StringArgumentType;
import net.minecraft.commands.CommandSourceStack;
import net.minecraft.commands.SharedSuggestionProvider;
import net.minecraft.core.BlockPos;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.level.Level;
import net.minecraftforge.event.RegisterCommandsEvent;
import static net.minecraft.commands.Commands.*;

final class CityCommands {
    private record Search(CommandSourceStack source, int size, CityPlanner.Options options, int index) {}
    private static final Map<ServerLevel, Search> SEARCHES = new HashMap<>();
    private record Preview(CityPlanner.Site site, TerrainAnalyzer.Result terrain, int lots, boolean skipProtected) {}
    private static final Map<ServerLevel, Map<String, Preview>> PREVIEWS = new WeakHashMap<>();

    static void register(RegisterCommandsEvent event) {
        event.getDispatcher().register(literal("city").requires(source -> source.hasPermission(2))
            .then(literal("generate").executes(c -> origin(c.getSource(), defaultSize(), "mixed", c.getSource().getLevel().getSeed()))
                .then(argument("size", IntegerArgumentType.integer(256, 2048))
                    .executes(c -> origin(c.getSource(), IntegerArgumentType.getInteger(c, "size"), "mixed", c.getSource().getLevel().getSeed()))
                    .then(argument("style", StringArgumentType.word())
                        .suggests((c, b) -> SharedSuggestionProvider.suggest(new String[]{"mixed","modern","japanese","european","cyberpunk"}, b))
                        .executes(c -> origin(c.getSource(), IntegerArgumentType.getInteger(c, "size"),
                                StringArgumentType.getString(c, "style"), c.getSource().getLevel().getSeed()))
                        .then(argument("seed", LongArgumentType.longArg())
                            .executes(c -> origin(c.getSource(), IntegerArgumentType.getInteger(c, "size"),
                                      StringArgumentType.getString(c, "style"), LongArgumentType.getLong(c, "seed")))))))
            .then(literal("find").executes(c -> startSiteSearch(c.getSource())))
            .then(literal("preview").executes(c -> preview(c.getSource())))
            .then(literal("confirm").executes(c -> tell(c.getSource(), "备份当前世界并检查规划范围后，输入 /city confirm backed_up。"))
                .then(literal("backed_up").executes(c -> confirm(c.getSource()))))
            .then(literal("status").executes(c -> status(c.getSource())))
            .then(literal("pause").executes(c -> control(c.getSource(), "running", "paused")))
            .then(literal("resume").executes(c -> control(c.getSource(), "paused", "running")))
            .then(literal("cancel").executes(c -> cancel(c.getSource())))
            .then(literal("undo").executes(c -> tell(c.getSource(), "请从生成前的完整世界备份恢复。当前版本不提供逐块撤销。")))
            .then(literal("config").executes(c -> tell(c.getSource(), "默认尺寸=" + defaultSize()
                + "；配置=" + CityConfig.options() + "；Tick 预算=" + CityConfig.BUDGET.get()
                + "ms；每 Tick 方块上限=" + CityConfig.CHANGES.get() + "；新世界自动生成=" + CityConfig.AUTO.get()))));
    }

    static int snap(int position) { return Math.floorDiv(position, 16) * 16; }
    static int defaultSize() { return snap(CityConfig.SIZE.get()); }

    private static Map<String, Preview> previews(ServerLevel level) {
        return PREVIEWS.computeIfAbsent(level, key -> new HashMap<>());
    }

    static void release(ServerLevel level) {
        PREVIEWS.remove(level);
        SEARCHES.remove(level);
    }

    private static int startSiteSearch(CommandSourceStack source) {
        var level = source.getLevel();
        if (level.dimension() != Level.OVERWORLD || level.isDebug()) return error(source, "请在主世界中选址。");
        var data = CityGenerationManager.data(level);
        if (data.autoCandidate >= 0 || SEARCHES.containsKey(level)) return tell(source, "正在搜索合适地形。");
        if (CityGenerationManager.queued(data)) return error(source, "已有施工任务。请先结束当前任务。");
        previews(level).remove(source.getTextName());
        int size = snap(CityConfig.AUTO_SIZE.get());
        SEARCHES.put(level, new Search(source, size, CityConfig.options(), 0));
        return tell(source, "正在原版出生点附近搜索 " + size + "×" + size + " 的建城地点。");
    }

    static void tickSiteSearch(ServerLevel level) {
        var search = SEARCHES.get(level);
        if (search == null) return;
        var source = search.source();
        try {
            var found = AutomaticCity.survey(level, search.index(), search.size(), search.options());
            if (found.isPresent()) {
                var candidate = found.get();
                var site = candidate.site();
                var layout = new CityPlanner(site);
                SEARCHES.remove(level);
                previews(level).put(source.getTextName(), new Preview(site, candidate.terrain(), layout.lots.size(), true));
                UrbanGenesis.LOGGER.info("[Urban Genesis] preview ready for {} blocks, origin {},{},{}",
                        site.size(), site.x(), site.y(), site.z());
                preview(source);
            } else if (search.index() + 1 == AutomaticCity.siteCount()) {
                SEARCHES.remove(level);
                error(source, "出生点周边没有找到适合的区域。可以在另一片平原用 /city generate 512 手动规划。");
            } else {
                SEARCHES.put(level, new Search(source, search.size(), search.options(), search.index() + 1));
            }
        } catch (RuntimeException failure) {
            SEARCHES.remove(level);
            error(source, "搜寻建城地点失败。可改用 /city generate 512 手动规划。");
            UrbanGenesis.LOGGER.error("[Urban Genesis] Could not survey a site.", failure);
        }
    }

    private static int origin(CommandSourceStack source, int size, String style, long seed) {
        return plan(source, snap((int)Math.floor(source.getPosition().x) - size / 2),
            snap((int)Math.floor(source.getPosition().z) - size / 2), size, style, seed);
    }

    static void select(CommandSourceStack source, int x, int z, BlockPos pos) {
        int ax = snap(Math.min(x, pos.getX())), az = snap(Math.min(z, pos.getZ()));
        int width = Math.max(Math.abs(snap(x) - snap(pos.getX())), Math.abs(snap(z) - snap(pos.getZ()))) + 16;
        plan(source, ax, az, width, "mixed", source.getLevel().getSeed());
    }

    private static int plan(CommandSourceStack source, int x, int z, int size, String style, long seed) {
        var level = source.getLevel();
        previews(level).remove(source.getTextName());
        if (level.dimension() != Level.OVERWORLD || level.isDebug()) return error(source, "请在主世界中规划。");
        if (size < 256 || size > 2048 || size % 16 != 0) return error(source, "边长须为 256～2048 范围内的 16 的倍数。");
        if (!level.getWorldBorder().isWithinBounds(new BlockPos(x, 0, z))
            || !level.getWorldBorder().isWithinBounds(new BlockPos(x + size - 1, 0, z + size - 1)))
            return error(source, "规划超出世界边界。");
        try {
            var urbanStyle = CityPlanner.Style.valueOf(style.toUpperCase(Locale.ROOT));
            var options = CityConfig.options();
            var terrain = TerrainAnalyzer.survey(level, x, z, size, options.height());
            var site = new CityPlanner.Site(x, terrain.y(), z, size, seed, urbanStyle, options);
            var layout = new CityPlanner(site);
            previews(level).put(source.getTextName(), new Preview(site, terrain, layout.lots.size(), false));
            return preview(source);
        } catch (IllegalArgumentException e) {
            return error(source, "规划失败：" + e.getMessage());
        }
    }

    private static int preview(CommandSourceStack source) {
        var result = previews(source.getLevel()).get(source.getTextName());
        if (result == null) return tell(source, "请先用 /city generate 创建规划。");
        var site = result.site();
        var terrain = result.terrain();
        long blocks = (long) site.size() * site.size() * (4 + site.options().height() / 3);
        return tell(source, "规划 " + site.size() + "×" + site.size() + "，" + site.style() + "，种子 " + site.seed()
            + "，" + result.lots() + " 地块，约 " + blocks + " 次方块变更（粗估）。X " + site.x() + "～" + (site.x() + site.size() - 1)
            + " / Z " + site.z() + "～" + (site.z() + site.size() - 1) + "，路面 Y=" + site.y()
            + "，样本高差 " + terrain.spread() + "，水域样本 " + terrain.wet() + "/49。"
            + (site.size() > 512 ? " 需探索至相应区块附近才会建设。" : "")
                        + (result.skipProtected() ? " 含方块实体的区块会避开。" : "")
+ " 施工会整地并可能覆盖已有建筑。备份后执行 /city confirm backed_up。");
    }

    private static int confirm(CommandSourceStack source) {
        var level = source.getLevel();
        var result = previews(level).get(source.getTextName());
        if (result == null) return error(source, "无待确认规划。");
        if (result.terrain().spread() > 26 || result.terrain().wet() > 25)
            return error(source, "坡度或原有水域占比过大，请换到更平坦的区域。");
        try {
            CityGenerationManager.start(level, result.site(), false, result.skipProtected());
            previews(level).remove(source.getTextName());
            return status(source);
        } catch (IllegalArgumentException e) {
            return error(source, e.getMessage());
        }
    }

    private static int status(CommandSourceStack source) {
        var data = CityGenerationManager.data(source.getLevel());
        if (data.autoCandidate >= 0) return tell(source, "正在出生点附近寻找自动建城地点。");
        if (SEARCHES.containsKey(source.getLevel())) return tell(source, "正在搜索城市预览地点。");
        if (data.site == null && data.autoExhausted)
            return tell(source, "自动选址未找到适合地形。可以用 /city find 生成预览。");
        if (data.site == null) return tell(source, "当前没有施工任务。");
        int side = data.site.size() / 16;
        return tell(source, "万象都市 " + data.state + "，已完成 " + data.completed.cardinality() + "/" + side * side
            + " 区块。市中心 X=" + (data.site.x() + data.site.size() / 2)
            + "，Z=" + (data.site.z() + data.site.size() / 2) + "。" + (data.protectedChunks.isEmpty() ? "" : " 保留了 " + data.protectedChunks.cardinality() + " 个含方块实体的区块。")
            + (data.issue.isEmpty() ? "" : " " + data.issue));
    }

    private static int control(CommandSourceStack source, String from, String to) {
        var data = CityGenerationManager.data(source.getLevel());
        if (!data.state.equals(from)) return error(source, "当前任务状态为 " + data.state + "。");
        data.state = to;
        data.issue = "";
        data.setDirty();
        return status(source);
    }

    private static int cancel(CommandSourceStack source) {
        var data = CityGenerationManager.data(source.getLevel());
        if (!CityGenerationManager.queued(data)) return error(source, "无施工任务。");
        data.state = "cancelled";
        data.setDirty();
        CityGenerationManager.release(source.getLevel());
        return tell(source, "任务已取消。已施工方块仍在世界中。");
    }

    private static int tell(CommandSourceStack source, String message) {
        source.sendSuccess(() -> Component.literal(message), false);
        return 1;
    }

    private static int error(CommandSourceStack source, String message) {
        source.sendFailure(Component.literal(message));
        return 0;
    }
}
