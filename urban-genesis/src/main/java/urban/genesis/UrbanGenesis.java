package urban.genesis;

import com.mojang.logging.LogUtils;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.item.CreativeModeTabs;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.entity.player.Player;
import net.minecraftforge.event.BuildCreativeModeTabContentsEvent;
import net.minecraftforge.event.entity.player.PlayerEvent;
import net.minecraft.core.registries.Registries;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.item.Item;
import net.minecraft.world.level.Level;
import net.minecraftforge.common.MinecraftForge;
import net.minecraftforge.event.TickEvent;
import net.minecraftforge.event.level.LevelEvent;
import net.minecraftforge.event.entity.player.PlayerInteractEvent;
import net.minecraftforge.fml.ModLoadingContext;
import net.minecraftforge.fml.common.Mod;
import net.minecraftforge.fml.config.ModConfig;
import net.minecraftforge.fml.javafmlmod.FMLJavaModLoadingContext;
import net.minecraftforge.registries.DeferredRegister;
import net.minecraftforge.registries.RegistryObject;
import org.slf4j.Logger;

@Mod(UrbanGenesis.ID)
public final class UrbanGenesis {
    static final String ID = "urban_genesis";
    static final Logger LOGGER = LogUtils.getLogger();
    private static final DeferredRegister<Item> ITEMS = DeferredRegister.create(Registries.ITEM, ID);
    private static final RegistryObject<Item> PLANNER = ITEMS.register("planner", () -> new Item(new Item.Properties().stacksTo(1)));

    private static final RegistryObject<Item> CITY_COMPASS = ITEMS.register("city_compass", CityCompassItem::new);
    public UrbanGenesis() {
        ModLoadingContext.get().registerConfig(ModConfig.Type.COMMON, CityConfig.SPEC);
        var modBus = FMLJavaModLoadingContext.get().getModEventBus();
        ITEMS.register(modBus);
        modBus.addListener(this::creativeTab);
        var bus = MinecraftForge.EVENT_BUS;
        bus.addListener(CityCommands::register);
        bus.addListener(this::tick);
        bus.addListener(this::newWorld);
        bus.addListener(this::unload);
        bus.addListener(this::select);
        bus.addListener(this::welcome);
    }

    private void tick(TickEvent.LevelTickEvent event) {
        if (event.phase == TickEvent.Phase.END && event.level instanceof ServerLevel level && level.dimension() == Level.OVERWORLD)
            CityGenerationManager.tick(level);
    }

    private void newWorld(LevelEvent.CreateSpawnPosition event) {
        if (CityConfig.AUTO.get() && event.getLevel() instanceof ServerLevel level
                && level.dimension() == Level.OVERWORLD && !level.isDebug()) AutomaticCity.markNewWorld(level);
    }

    private void creativeTab(BuildCreativeModeTabContentsEvent event) {
        if (event.getTabKey() == CreativeModeTabs.TOOLS_AND_UTILITIES) event.accept(CITY_COMPASS.get());
    }

    private void welcome(PlayerEvent.PlayerLoggedInEvent event) {
        if (!(event.getEntity() instanceof ServerPlayer player)) return;
        var city = CityGenerationManager.data(player.serverLevel().getServer().overworld());
        if (city.autoCandidate >= 0)
            player.sendSystemMessage(Component.translatable("message.urban_genesis.city.searching"));
        else if (city.autoExhausted)
            player.sendSystemMessage(Component.translatable("message.urban_genesis.city.no_site"));
        if (city.autoCandidate < 0 && !city.automatic) return;
        var data = player.getPersistentData();
        var persisted = data.getCompound(Player.PERSISTED_NBT_TAG);
        if (persisted.getBoolean("UrbanGenesisCompassGiven")) return;
        persisted.putBoolean("UrbanGenesisCompassGiven", true);
        data.put(Player.PERSISTED_NBT_TAG, persisted);
        var compass = new ItemStack(CITY_COMPASS.get());
        if (!player.addItem(compass)) player.drop(compass, false);
    }
    private void unload(LevelEvent.Unload event) {
        if (event.getLevel() instanceof ServerLevel level) {
            CityGenerationManager.release(level);
            CityCommands.release(level);
        }
    }

    private void select(PlayerInteractEvent.RightClickBlock event) {
        if (!(event.getLevel() instanceof ServerLevel level) || level.dimension() != Level.OVERWORLD
                || event.getHand() != InteractionHand.MAIN_HAND || !event.getItemStack().is(PLANNER.get())
                || !event.getEntity().hasPermissions(2)) return;
        var player = event.getEntity();
        var tag = event.getItemStack().getOrCreateTag();
        var pos = event.getPos();
        if (player.isShiftKeyDown() || !tag.contains("UrbanX")) {
            tag.putInt("UrbanX", pos.getX());
            tag.putInt("UrbanZ", pos.getZ());
            player.sendSystemMessage(Component.literal("已记录第一角。右键另一角，潜行右键重设第一角。"));
        } else {
            CityCommands.select(player.createCommandSourceStack(), tag.getInt("UrbanX"), tag.getInt("UrbanZ"), pos);
        }
        event.setCancellationResult(InteractionResult.SUCCESS);
        event.setCanceled(true);
    }
}
