package nl.modernliving.block;

import nl.modernliving.registry.MLBlocks;
import net.minecraft.core.BlockPos;
import net.minecraft.network.chat.Component;
import net.minecraft.world.entity.player.Inventory;
import net.minecraft.world.inventory.AbstractContainerMenu;
import net.minecraft.world.inventory.SmokerMenu;
import net.minecraft.world.item.crafting.RecipeType;
import net.minecraft.world.level.block.entity.AbstractFurnaceBlockEntity;
import net.minecraft.world.level.block.state.BlockState;

/** A smoker inside a stove or microwave. */
public class ApplianceBlockEntity extends AbstractFurnaceBlockEntity {
    public ApplianceBlockEntity(BlockPos pos, BlockState state) {
        super(MLBlocks.APPLIANCE_BE, pos, state, RecipeType.SMOKING);
    }

    @Override
    protected Component getDefaultName() {
        return getBlockState().getBlock().getName();
    }

    @Override
    protected AbstractContainerMenu createMenu(int id, Inventory inventory) {
        return new SmokerMenu(id, inventory, this, dataAccess);
    }
}
