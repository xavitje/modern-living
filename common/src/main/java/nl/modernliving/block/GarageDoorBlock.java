package nl.modernliving.block;

import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.BlockGetter;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.redstone.Orientation;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.shapes.CollisionContext;
import net.minecraft.world.phys.shapes.Shapes;
import net.minecraft.world.phys.shapes.VoxelShape;
import org.jspecify.annotations.Nullable;

import java.util.ArrayDeque;
import java.util.ArrayList;
import java.util.HashSet;
import java.util.List;
import java.util.Set;

/**
 * Garage door panels: build a wall of them (up to 64), click one or give it a redstone signal and the whole door rolls up
 * (MODE 1 = open: only the rolled-up part at the top of the top row stays, nothing to bump into).
 */
public class GarageDoorBlock extends FurnitureBlock {
    private static final int MAX = 64;
    /** Open: a thin strip at the top to click on again; you walk through the rest. */
    private static final VoxelShape OPEN = Block.box(0, 14, 0, 16, 16, 16);

    public GarageDoorBlock(Properties properties, Spec spec) {
        super(properties, spec);
    }

    /** Every panel of the same door: same block, same facing, connected in the wall's plane. */
    private List<BlockPos> door(Level level, BlockPos start, Direction facing) {
        Direction side = facing.getClockWise();
        Set<BlockPos> seen = new HashSet<>(List.of(start));
        ArrayDeque<BlockPos> todo = new ArrayDeque<>(List.of(start));
        List<BlockPos> out = new ArrayList<>();
        while (!todo.isEmpty() && out.size() < MAX) {
            BlockPos p = todo.poll();
            out.add(p);
            for (BlockPos n : new BlockPos[]{p.above(), p.below(), p.relative(side), p.relative(side.getOpposite())}) {
                BlockState s = level.getBlockState(n);
                if (seen.add(n) && s.is(this) && s.getValue(FACING) == facing) todo.add(n);
            }
        }
        return out;
    }

    private void set(Level level, BlockPos pos, BlockState state, boolean open) {
        if ((state.getValue(MODE) > 0) == open) return;
        for (BlockPos p : door(level, pos, state.getValue(FACING))) {
            level.setBlock(p, level.getBlockState(p).setValue(MODE, open ? 1 : 0), Block.UPDATE_CLIENTS);
        }
        level.playSound(null, pos, open ? SoundEvents.IRON_TRAPDOOR_OPEN : SoundEvents.IRON_TRAPDOOR_CLOSE, SoundSource.BLOCKS, 1f, 0.6f);
    }

    @Override
    protected InteractionResult useWithoutItem(BlockState state, Level level, BlockPos pos, Player player, BlockHitResult hit) {
        if (!level.isClientSide()) set(level, pos, state, state.getValue(MODE) == 0);
        return InteractionResult.SUCCESS;
    }

    @Override
    protected void neighborChanged(BlockState state, Level level, BlockPos pos, Block block, @Nullable Orientation o, boolean moved) {
        if (level.isClientSide()) return;
        boolean powered = level.hasNeighborSignal(pos);
        // only a change of power at this panel moves the door, so a lever opens and closes it
        if (powered != state.getValue(MODE) > 0 && block != this) set(level, pos, state, powered);
    }

    @Override
    protected VoxelShape getShape(BlockState state, BlockGetter level, BlockPos pos, CollisionContext ctx) {
        return state.getValue(MODE) > 0 ? OPEN : super.getShape(state, level, pos, ctx);
    }

    @Override
    protected VoxelShape getCollisionShape(BlockState state, BlockGetter level, BlockPos pos, CollisionContext ctx) {
        return state.getValue(MODE) > 0 ? Shapes.empty() : super.getShape(state, level, pos, ctx);
    }
}
