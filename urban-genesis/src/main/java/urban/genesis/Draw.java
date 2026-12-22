package urban.genesis;

import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.BlockState;

// The array contains only instructions for the current chunk. Null leaves terrain alone.
final class Draw {
    final int x, z, low, high;
    final BlockState[] states;

    Draw(int x, int z, int low, int high) {
        this.x = x;
        this.z = z;
        this.low = low;
        this.high = high;
        this.states = new BlockState[(high - low + 1) * 256];
    }

    int index(int x, int y, int z) {
        return ((y - low) * 16 + z - this.z) * 16 + x - this.x;
    }

    void set(int x, int y, int z, Block block) { set(x, y, z, block.defaultBlockState()); }

    void set(int x, int y, int z, BlockState state) {
        if (x >= this.x && x < this.x + 16 && z >= this.z && z < this.z + 16 && y >= low && y <= high)
            states[index(x, y, z)] = state;
    }

    void fill(int x1, int y1, int z1, int x2, int y2, int z2, Block b) {
        BlockState state = b.defaultBlockState();
        for (int y = Math.max(y1, low); y <= Math.min(y2, high); y++)
            for (int z = Math.max(z1, this.z); z <= Math.min(z2, this.z + 15); z++)
                for (int x = Math.max(x1, this.x); x <= Math.min(x2, this.x + 15); x++)
                    states[index(x, y, z)] = state;
    }

    void clear(int x, int y, int z) { set(x, y, z, Blocks.AIR); }
}
