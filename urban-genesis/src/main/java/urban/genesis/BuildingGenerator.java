package urban.genesis;

import net.minecraft.core.Direction;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.StairBlock;
import net.minecraft.world.level.block.state.BlockState;
import static urban.genesis.CityPlanner.Use.*;

final class BuildingGenerator {
    record Shape(int width, int depth, int inset, int mode, int floor, int floors) {
        boolean has(int u, int v) {
            int a = width / 2, b = depth / 2;
            if (u < inset || u >= width - inset || v < inset || v >= depth - inset) return false;
            return switch (mode) {
                case 1 -> v >= b - 3 || Math.abs(u - a) <= a - inset - 4;
                case 2 -> v < b - 1 || Math.abs(u - a) <= 5 || u <= inset + 4 || u >= width - inset - 5;
                case 3 -> v <= b + 4 || Math.abs(u - a) <= 6;
                case 4 -> floor < 2 || v >= b - 3 && v <= b + 4 || Math.abs(u - a) >= 4;
                case 5 -> Math.abs(u - a) <= 6 || Math.abs(v - b) <= 5;
                default -> true;
            };
        }

        boolean edge(int u, int v) {
            return !has(u - 1, v) || !has(u + 1, v) || !has(u, v - 1) || !has(u, v + 1);
        }
    }

    record Frame(Draw draw, CityPlanner.Lot lot, int x, int y, int z, int w, int d, CityPlanner.Style style) {
        int worldZ(int v) { return lot.north() ? z + v : z + d - 1 - v; }
        boolean inChunk(int u, int v) {
            int worldX = x + u, worldZ = worldZ(v);
            return worldX >= draw.x && worldX < draw.x + 16 && worldZ >= draw.z && worldZ < draw.z + 16;
        }
        void set(int u, int h, int v, Block block) { draw.set(x + u, y + h, worldZ(v), block); }
        void set(int u, int h, int v, BlockState state) { draw.set(x + u, y + h, worldZ(v), state); }
        void clear(int u, int h, int v) { set(u, h, v, Blocks.AIR); }
        void stairs(int u, int h, int v, Block stairs, Direction facing) {
            Direction actual = !lot.north() && (facing == Direction.NORTH || facing == Direction.SOUTH)
                    ? facing.getOpposite() : facing;
            set(u, h, v, stairs.defaultBlockState().setValue(StairBlock.FACING, actual));
        }
    }

    static void draw(Draw draw, CityPlanner.Site site, CityPlanner.Lot lot) {
        int w = lot.w() - 6, d = lot.d() - 6;
        var f = new Frame(draw, lot, site.x() + lot.x() + 3, site.y(), site.z() + lot.z() + 3, w, d, site.style());
        var palette = FacadeGenerator.palette(lot, site.style());
        int mode = switch (lot.use()) {
            case TWIN -> 4;
            case LANDMARK -> 5;
            case HOSPITAL, APARTMENTS, HOTEL, SCHOOL -> w >= 18 && d >= 18 ? 2 : 0;
            case STATION, MALL, FACTORY -> w >= 18 && d >= 18 ? 3 : 0;
            case VILLA, TERRACE, GLASS -> w >= 20 && d >= 20 ? 1 : 0;
            default -> 0;
        };
        for (int floor = 0; floor < lot.floors(); floor++) {
            var shape = shape(lot, w, d, mode, floor);
            var upper = floor + 1 < lot.floors() ? shape(lot, w, d, mode, floor + 1) : null;
            for (int v = 0; v < d; v++) {
                for (int u = 0; u < w; u++) {
                    if (!f.inChunk(u, v) || !shape.has(u, v)) continue;
                    int h = floor * 5;
                    if (!InteriorGenerator.stairOpening(f, floor, u, v))
                        f.set(u, h, v, floor == 0 && (u + v) % 7 == 0 ? palette.trim() : palette.floor());
                    if (shape.edge(u, v)) FacadeGenerator.wall(f, shape, palette, u, v, floor);
                    else InteriorGenerator.room(f, shape, palette, u, v, floor, site.options().interior());
                    if (upper == null) FacadeGenerator.roof(f, shape, palette, u, v);
                    else if (!upper.has(u, v)) FacadeGenerator.terrace(f, shape, palette, u, v);
                }
            }
            InteriorGenerator.stairs(f, floor, lot.floors(), palette);
            if (floor == 0) FacadeGenerator.entry(f, palette);
        }
        FacadeGenerator.roofEquipment(f, palette);
    }

    private static Shape shape(CityPlanner.Lot lot, int w, int d, int mode, int floor) {
        int inset = switch (lot.use()) {
            case TERRACE, LANDMARK -> Math.min(floor / 2, Math.min(w, d) / 2 - 6);
            case GLASS -> Math.min(floor / 5, Math.min(w, d) / 2 - 6);
            default -> 0;
        };
        return new Shape(w, d, Math.max(0, inset), mode, floor, lot.floors());
    }
}
