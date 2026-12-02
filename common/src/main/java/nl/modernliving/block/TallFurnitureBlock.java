package nl.modernliving.block;

import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.util.RandomSource;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.context.BlockPlaceContext;
import net.minecraft.world.level.BlockGetter;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.LevelReader;
import net.minecraft.world.level.ScheduledTickAccess;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.entity.BlockEntity;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.StateDefinition;
import net.minecraft.world.level.block.state.properties.BlockStateProperties;
import net.minecraft.world.level.block.state.properties.DoubleBlockHalf;
import net.minecraft.world.level.block.state.properties.EnumProperty;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.shapes.CollisionContext;
import net.minecraft.world.phys.shapes.VoxelShape;
import org.jspecify.annotations.Nullable;

import java.util.EnumMap;
import java.util.Map;

/** Two blocks high (fridge, wardrobe, shower): the lower half has the model and the storage, the upper half follows it. */
public class TallFurnitureBlock extends FurnitureBlock {
    public static final EnumProperty<DoubleBlockHalf> HALF = BlockStateProperties.DOUBLE_BLOCK_HALF;
    private final Map<Direction, VoxelShape> upper = new EnumMap<>(Direction.class);

    public TallFurnitureBlock(Properties properties, Spec spec) {
        super(properties, spec);
        registerDefaultState(defaultBlockState().setValue(HALF, DoubleBlockHalf.LOWER));
        double[][] up = new double[spec.boxes().length][];
        for (int i = 0; i < up.length; i++) {
            double[] b = spec.boxes()[i];
            up[i] = new double[]{b[0], Math.max(0, b[1] - 16), b[2], b[3], Math.max(0, b[4] - 16), b[5]};
        }
        for (Direction d : Direction.Plane.HORIZONTAL) upper.put(d, shape(up, d));
    }

    @Override
    protected void createBlockStateDefinition(StateDefinition.Builder<Block, BlockState> builder) {
        super.createBlockStateDefinition(builder);
        builder.add(HALF);
    }

    private static boolean isUpper(BlockState s) {
        return s.getValue(HALF) == DoubleBlockHalf.UPPER;
    }

    @Override
    public @Nullable BlockState getStateForPlacement(BlockPlaceContext ctx) {
        BlockPos pos = ctx.getClickedPos();
        if (pos.getY() >= ctx.getLevel().getMaxY() || !ctx.getLevel().getBlockState(pos.above()).canBeReplaced(ctx)) return null;
        return super.getStateForPlacement(ctx);
    }

    @Override
    public void setPlacedBy(Level level, BlockPos pos, BlockState state, @Nullable LivingEntity by, ItemStack stack) {
        level.setBlock(pos.above(), state.setValue(HALF, DoubleBlockHalf.UPPER), Block.UPDATE_ALL);
    }

    @Override
    protected BlockState updateShape(BlockState state, LevelReader level, ScheduledTickAccess ticks, BlockPos pos, Direction dir,
                                     BlockPos otherPos, BlockState other, RandomSource random) {
        boolean towardsOther = dir == (isUpper(state) ? Direction.DOWN : Direction.UP);
        if (towardsOther && !(other.is(this) && other.getValue(HALF) != state.getValue(HALF))) return Blocks.AIR.defaultBlockState();
        return super.updateShape(state, level, ticks, pos, dir, otherPos, other, random);
    }

    @Override
    public BlockState playerWillDestroy(Level level, BlockPos pos, BlockState state, Player player) {
        // Creative: breaking the top must not make the bottom drop the item (like doors).
        if (!level.isClientSide() && player.isCreative() && isUpper(state)) {
            BlockPos below = pos.below();
            if (level.getBlockState(below).is(this)) level.setBlock(below, Blocks.AIR.defaultBlockState(), Block.UPDATE_ALL | Block.UPDATE_SUPPRESS_DROPS);
        }
        return super.playerWillDestroy(level, pos, state, player);
    }

    @Override
    protected InteractionResult useWithoutItem(BlockState state, Level level, BlockPos pos, Player player, BlockHitResult hit) {
        if (isUpper(state)) {
            BlockState lower = level.getBlockState(pos.below());
            return lower.is(this) ? super.useWithoutItem(lower, level, pos.below(), player, hit) : InteractionResult.PASS;
        }
        return super.useWithoutItem(state, level, pos, player, hit);
    }

    @Override
    protected VoxelShape getShape(BlockState state, BlockGetter level, BlockPos pos, CollisionContext ctx) {
        return isUpper(state) ? upper.get(state.getValue(FACING)) : super.getShape(state, level, pos, ctx);
    }

    @Override
    public @Nullable BlockEntity newBlockEntity(BlockPos pos, BlockState state) {
        return isUpper(state) ? null : super.newBlockEntity(pos, state);
    }
}
