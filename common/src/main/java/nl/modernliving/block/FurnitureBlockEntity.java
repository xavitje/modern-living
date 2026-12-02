package nl.modernliving.block;

import nl.modernliving.registry.MLBlocks;
import net.minecraft.core.BlockPos;
import net.minecraft.core.NonNullList;
import net.minecraft.network.chat.Component;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.ContainerHelper;
import net.minecraft.world.entity.ContainerUser;
import net.minecraft.world.entity.player.Inventory;
import net.minecraft.world.inventory.AbstractContainerMenu;
import net.minecraft.world.inventory.ChestMenu;
import net.minecraft.world.inventory.MenuType;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.block.entity.RandomizableContainerBlockEntity;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.storage.ValueInput;
import net.minecraft.world.level.storage.ValueOutput;

/** The storage inside a cabinet, fridge, wardrobe, desk...: 9, 18 or 27 slots, like a chest. */
public class FurnitureBlockEntity extends RandomizableContainerBlockEntity {
    private NonNullList<ItemStack> items;

    public FurnitureBlockEntity(BlockPos pos, BlockState state) {
        super(MLBlocks.STORAGE_BE, pos, state);
        items = NonNullList.withSize(slots(state), ItemStack.EMPTY);
    }

    private static int slots(BlockState state) {
        return state.getBlock() instanceof FurnitureBlock f ? Math.max(9, f.spec.slots()) : 27;
    }

    @Override
    public int getContainerSize() {
        return items.size();
    }

    @Override
    protected NonNullList<ItemStack> getItems() {
        return items;
    }

    @Override
    protected void setItems(NonNullList<ItemStack> list) {
        items = list;
    }

    @Override
    protected Component getDefaultName() {
        return getBlockState().getBlock().getName();
    }

    @Override
    protected AbstractContainerMenu createMenu(int id, Inventory inventory) {
        int rows = items.size() / 9;
        MenuType<?> type = rows == 1 ? MenuType.GENERIC_9x1 : rows == 2 ? MenuType.GENERIC_9x2 : MenuType.GENERIC_9x3;
        return new ChestMenu(type, id, inventory, this, rows);
    }

    @Override
    protected void saveAdditional(ValueOutput out) {
        super.saveAdditional(out);
        if (!trySaveLootTable(out)) ContainerHelper.saveAllItems(out, items);
    }

    @Override
    protected void loadAdditional(ValueInput in) {
        super.loadAdditional(in);
        items = NonNullList.withSize(getContainerSize(), ItemStack.EMPTY);
        if (!tryLoadLootTable(in)) ContainerHelper.loadAllItems(in, items);
    }

    @Override
    public void startOpen(ContainerUser user) {
        if (level != null && !remove) level.playSound(null, worldPosition, sound(true), SoundSource.BLOCKS, 0.5f, 1.1f);
    }

    @Override
    public void stopOpen(ContainerUser user) {
        if (level != null && !remove) level.playSound(null, worldPosition, sound(false), SoundSource.BLOCKS, 0.5f, 1.1f);
    }

    private net.minecraft.sounds.SoundEvent sound(boolean open) {
        boolean cold = getBlockState().getBlock() instanceof FurnitureBlock f && f.spec.id().contains("fridge");
        if (cold) return open ? SoundEvents.IRON_DOOR_OPEN : SoundEvents.IRON_DOOR_CLOSE;
        return open ? SoundEvents.BARREL_OPEN : SoundEvents.BARREL_CLOSE;
    }
}
