package urban.genesis;

import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResultHolder;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.Level;

final class CityCompassItem extends Item {
    CityCompassItem() { super(new Properties().stacksTo(1)); }

    @Override
    public InteractionResultHolder<ItemStack> use(Level level, Player player, InteractionHand hand) {
        var stack = player.getItemInHand(hand);
        if (!(player instanceof ServerPlayer traveler)) return InteractionResultHolder.sidedSuccess(stack, level.isClientSide);
        var destination = CityTravel.nearestLanding(traveler.serverLevel(), traveler.getX(), traveler.getZ());
        traveler.getCooldowns().addCooldown(this, destination.isPresent() ? 60 : 20);
        if (destination.isEmpty()) {
            traveler.displayClientMessage(Component.translatable("message.urban_genesis.compass.no_city"), true);
            return InteractionResultHolder.fail(stack);
        }
        var pos = destination.get();
        traveler.stopRiding();
        traveler.teleportTo(traveler.serverLevel().getServer().overworld(), pos.getX() + 0.5, pos.getY(), pos.getZ() + 0.5,
                traveler.getYRot(), traveler.getXRot());
        traveler.resetFallDistance();
        traveler.displayClientMessage(Component.translatable("message.urban_genesis.compass.arrived"), true);
        return InteractionResultHolder.consume(stack);
    }
}
