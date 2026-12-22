package urban.genesis;

import java.util.Comparator;
import java.util.Optional;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.dimension.DimensionType;

final class CityTravel {
    static Optional<BlockPos> nearestLanding(ServerLevel from, double x, double z) {
        var overworld = from.getServer().overworld();
        double scale = DimensionType.getTeleportationScale(from.dimensionType(), overworld.dimensionType());
        double worldX = x * scale, worldZ = z * scale;
        return CityGenerationManager.data(overworld).cities().stream()
                .sorted(Comparator.<CityPlanner.Site>comparingDouble(site -> distanceToArea(site, worldX, worldZ))
                        .thenComparingDouble(site -> distanceToCenter(site, worldX, worldZ)))
                .map(site -> roadLanding(overworld, site)).flatMap(Optional::stream).findFirst();
    }

    private static double distanceToArea(CityPlanner.Site s, double x, double z) {
        double dx = Math.max(0, Math.max(s.x() - x, x - (s.x() + s.size())));
        double dz = Math.max(0, Math.max(s.z() - z, z - (s.z() + s.size())));
        return dx * dx + dz * dz;
    }

    private static double distanceToCenter(CityPlanner.Site s, double x, double z) {
        double dx = s.x() + s.size() / 2.0 - x, dz = s.z() + s.size() / 2.0 - z;
        return dx * dx + dz * dz;
    }

    private static Optional<BlockPos> roadLanding(ServerLevel level, CityPlanner.Site site) {
        var plan = new CityPlanner(site);
        int mx = plan.streetsX.length / 2, mz = plan.streetsZ.length / 2;
        for (int i : new int[]{mx - 1, mx + 1, 1, plan.streetsX.length - 2}) {
            for (int j : new int[]{mz, mz - 1, mz + 1}) {
                for (int dx : new int[]{0, -2, 2}) {
                    var pos = new BlockPos(site.x() + plan.streetsX[i] + dx, site.y() + 1,
                            site.z() + plan.streetsZ[j]);
                    if (!level.getWorldBorder().isWithinBounds(pos) || level.isOutsideBuildHeight(pos.above())) continue;
                    var support = pos.below();
                    var road = level.getBlockState(support);
                    if (!road.is(Blocks.GRAY_CONCRETE) && !road.is(Blocks.GRAY_CONCRETE_POWDER)
                        && !road.is(Blocks.WHITE_CONCRETE) && !road.is(Blocks.YELLOW_CONCRETE)) continue;
                    if (road.isFaceSturdy(level, support, Direction.UP) && level.isEmptyBlock(pos)
                        && level.isEmptyBlock(pos.above())) return Optional.of(pos);
                }
            }
        }
        return Optional.empty();
    }
}
