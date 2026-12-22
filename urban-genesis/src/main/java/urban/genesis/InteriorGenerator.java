package urban.genesis;

import net.minecraft.core.Direction;
import net.minecraft.world.level.block.BedBlock;
import static urban.genesis.CityPlanner.Use.*;
import net.minecraft.world.level.block.state.properties.BedPart;
import static net.minecraft.world.level.block.Blocks.*;

final class InteriorGenerator {
    static boolean stairOpening(BuildingGenerator.Frame f, int floor, int u, int v) {
        if (floor == 0) return false;
        int h = f.w() / 2;
        int lane = f.d() / 2 + ((floor & 1) == 1 ? -1 : 1);
        return v == lane && u >= h - 2 && u <= h + 2;
    }

    static void stairs(BuildingGenerator.Frame f, int floor, int floors, FacadeGenerator.Palette p) {
        if (floor + 1 >= floors) return;
        boolean east = (floor & 1) == 0;
        int h = f.w() / 2, lane = f.d() / 2 + (east ? -1 : 1);
        for (int i = 0; i < 5; i++) {
            int u = h + (east ? i - 2 : 2 - i);
            int y = floor * 5 + 1 + i;
            f.stairs(u, y, lane, POLISHED_ANDESITE_STAIRS, east ? Direction.EAST : Direction.WEST);
            if (i > 0) f.set(u, y - 1, lane, p.band());
            f.clear(u, y + 1, lane);
            f.clear(u, y + 2, lane);
        }
    }

    static void room(BuildingGenerator.Frame f, BuildingGenerator.Shape s, FacadeGenerator.Palette p,
                     int u, int v, int floor, int detail) {
        int a = f.w() / 2, b = f.d() / 2, y = floor * 5;
        if (Math.abs(u - a) == 1 && v % 6 == 2 && Math.abs(v - b) > 2)
            LightingGenerator.ceiling(f, u, y + 4, v, floor);
        if (detail == 0 || Math.abs(u - a) <= 1 || Math.abs(v - b) <= 2
            || Math.abs(u - a) <= 4 && Math.abs(v - b) <= 3) return;
        boolean left = u < a;
        if (v >= 4 && (v - 4) % 7 == 0 && Math.abs(u - a) != 3) {
            f.set(u, y + 1, v, p.body());
            f.set(u, y + 2, v, p.body());
            f.set(u, y + 3, v, p.body());
            return;
        }
        if (detail == 1 || v < 2 || !s.has(u + 1, v) || s.edge(u + 1, v)) return;
        int row = Math.floorMod(v - 5, 7);
        int col = Math.floorMod(u, 6);
        if (row == 1 && col == 2) {
            switch (f.lot().use()) {
                case VILLA, ROW, APARTMENTS, HOTEL -> {
                    if (left) {
                        var bed = WHITE_BED.defaultBlockState().setValue(BedBlock.FACING, Direction.EAST);
                        f.set(u, y + 1, v, bed.setValue(BedBlock.PART, BedPart.FOOT));
                        f.set(u + 1, y + 1, v, bed.setValue(BedBlock.PART, BedPart.HEAD));
                    } else f.set(u, y + 1, v, SMOKER);
                }
                case LIBRARY -> f.set(u, y + 1, v, BOOKSHELF);
                case FACTORY -> f.set(u, y + 1, v, BARREL);
                case HOSPITAL -> f.set(u, y + 1, v, WHITE_WOOL);
                case MALL, JAPANESE -> f.set(u, y + 1, v, p.accent());
                default -> f.set(u, y + 1, v, SPRUCE_SLAB);
            }
        }
        if (row == 2 && col == 2) f.stairs(u, y + 1, v, DARK_OAK_STAIRS, Direction.SOUTH);
        if (row == 4 && col == 2 && f.lot().use() == urban.genesis.CityPlanner.Use.LIBRARY)
            for (int i = 1; i <= 3; i++) f.set(u, y + i, v, BOOKSHELF);
        if (row == 3 && col == 2 && !left && (f.lot().use() == VILLA || f.lot().use() == APARTMENTS))
            f.set(u, y + 1, v, CAULDRON);
    }
}
