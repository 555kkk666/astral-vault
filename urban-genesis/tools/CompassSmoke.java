package urban.genesis.test;

import com.mojang.authlib.GameProfile;
import java.util.UUID;
import net.minecraft.commands.Commands;
import net.minecraft.core.BlockPos;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.item.ItemCooldowns;
import net.minecraft.world.item.ItemStack;
import net.minecraftforge.common.MinecraftForge;
import net.minecraftforge.common.util.FakePlayer;
import net.minecraftforge.event.RegisterCommandsEvent;
import net.minecraftforge.fml.common.Mod;
import net.minecraftforge.registries.ForgeRegistries;

@Mod("urban_genesis_smoke")
public final class CompassSmoke {
    private static final ResourceLocation COMPASS = new ResourceLocation("urban_genesis", "city_compass");

    public CompassSmoke() {
        MinecraftForge.EVENT_BUS.addListener(this::register);
    }

    private void register(RegisterCommandsEvent event) {
        event.getDispatcher().register(Commands.literal("urban_compass_smoke").requires(s -> s.hasPermission(2))
                .executes(c -> exercise(c.getSource().getLevel(), false))
                .then(Commands.literal("empty").executes(c -> exercise(c.getSource().getLevel(), true))));
    }

    private int exercise(ServerLevel level, boolean empty) {
        var item = ForgeRegistries.ITEMS.getValue(COMPASS);
        if (item == null || level.getRecipeManager().byKey(COMPASS).isEmpty())
            throw new IllegalStateException("City Compass item or recipe missing");
        var scout = new Scout(level);
        scout.setPos(4000, 90, 4000);
        scout.setItemInHand(InteractionHand.MAIN_HAND, new ItemStack(item));
        var result = item.use(level, scout, InteractionHand.MAIN_HAND);
        if (empty) {
            if (scout.landing != null || result.getResult().consumesAction())
                throw new IllegalStateException("Empty catalog allowed travel");
            com.mojang.logging.LogUtils.getLogger().info("URBAN_COMPASS_EMPTY_OK");
            return 1;
        }
        if (scout.landing == null || !result.getResult().consumesAction()
                || scout.getItemInHand(InteractionHand.MAIN_HAND).getCount() != 1
                || !scout.getCooldowns().isOnCooldown(item))
            throw new IllegalStateException("Compass did not select a city or handled its stack incorrectly");
        if (!level.isEmptyBlock(scout.landing) || !level.isEmptyBlock(scout.landing.above())
                || level.isEmptyBlock(scout.landing.below()))
            throw new IllegalStateException("Compass selected an unsafe destination");
        com.mojang.logging.LogUtils.getLogger().info("URBAN_COMPASS_LANDING_OK {}", scout.landing);
        return 1;
    }

    private static final class Scout extends FakePlayer {
        private final ItemCooldowns cooldowns = new ItemCooldowns();
        private BlockPos landing;

        Scout(ServerLevel level) {
            super(level, new GameProfile(UUID.fromString("9406609c-2b54-40f1-aa4f-a12e7e548a88"), "UrbanScout"));
        }

        @Override
        public ItemCooldowns getCooldowns() { return cooldowns; }

        @Override
        public void teleportTo(ServerLevel level, double x, double y, double z, float yaw, float pitch) {
            landing = BlockPos.containing(x, y, z);
        }
    }
}
