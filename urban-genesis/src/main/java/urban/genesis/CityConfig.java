package urban.genesis;

import net.minecraftforge.common.ForgeConfigSpec;

final class CityConfig {
    static final ForgeConfigSpec SPEC;
    static final ForgeConfigSpec.IntValue SIZE, AUTO_SIZE, DENSITY, HEIGHT, INTERIOR, ROAD, GREEN, BUDGET, CHANGES;
    static final ForgeConfigSpec.BooleanValue AUTO;
    static {
        var b = new ForgeConfigSpec.Builder();
        SIZE = b.comment("默认命令城市边长，256–2048，规划时向下对齐到 16。").defineInRange("size", 512, 256, 2048);
        DENSITY = b.comment("外围街区建筑密度（百分比）。").defineInRange("density", 85, 20, 100);
        HEIGHT = b.comment("建筑层数上限，每层 5 方块。").defineInRange("height", 14, 2, 20);
        INTERIOR = b.comment("室内细节：0 楼梯与照明，1 隔间，2 家具。").defineInRange("interior", 2, 0, 2);
        ROAD = b.comment("主干道半宽，完整路面宽度是两倍加一。").defineInRange("roadHalfWidth", 5, 4, 7);
        GREEN = b.comment("外围绿地概率（百分比）。").defineInRange("greenPercent", 15, 0, 75);
        BUDGET = b.comment("每 Tick 的方块写入时间预算（毫秒），区块加载由游戏调度。").defineInRange("tickMillis", 5, 1, 18);
        CHANGES = b.comment("每 Tick 最多有效方块变更。").defineInRange("blocksPerTick", 1200, 100, 8000);
        AUTO = b.comment("在新主世界生成时调查出生点附近，并自动开始建城。").define("generateOnWorldCreation", true);
        AUTO_SIZE = b.comment("自动城市边长，向下对齐到 16。").defineInRange("automaticCitySize", 512, 256, 512);
        SPEC = b.build();
    }

    static CityPlanner.Options options() {
        return new CityPlanner.Options(DENSITY.get(), HEIGHT.get(), INTERIOR.get(), ROAD.get(), GREEN.get());
    }
}
