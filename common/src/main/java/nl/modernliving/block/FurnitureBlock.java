package nl.modernliving.block;

import nl.modernliving.entity.SeatEntity;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.util.RandomSource;
import net.minecraft.util.StringRepresentable;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.context.BlockPlaceContext;
import net.minecraft.world.level.BlockGetter;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.LevelReader;
import net.minecraft.world.level.ScheduledTickAccess;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.EntityBlock;
import net.minecraft.world.level.block.HorizontalDirectionalBlock;
import net.minecraft.world.level.block.Mirror;
import net.minecraft.world.level.block.Rotation;
import net.minecraft.world.level.block.entity.BlockEntity;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.StateDefinition;
import net.minecraft.world.level.block.state.properties.EnumProperty;
import net.minecraft.world.level.block.state.properties.IntegerProperty;
import net.minecraft.world.level.redstone.Orientation;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.shapes.CollisionContext;
import net.minecraft.world.phys.shapes.Shapes;
import net.minecraft.world.phys.shapes.VoxelShape;
import org.jspecify.annotations.Nullable;

import java.util.EnumMap;
import java.util.Map;

/**
 * One piece of furniture, described by its {@link Spec}: what it looks like (shape boxes), whether you can sit on it,
 * whether it has storage, whether a click switches it (on/off, TV channels), whether redstone switches it, whether it
 * links up with the same piece next to it (sofas), and any effect (the shower's water).
 */
public class FurnitureBlock extends Block implements EntityBlock {
    public static final EnumProperty<Direction> FACING = HorizontalDirectionalBlock.FACING;
    /** 0 = off; 1..3 = on (a TV's channel). */
    public static final IntegerProperty MODE = IntegerProperty.create("mode", 0, 3);
    public static final EnumProperty<Link> LINK = EnumProperty.create("link", Link.class);

    public enum Link implements StringRepresentable {
        SINGLE, LEFT, MIDDLE, RIGHT;

        @Override
        public String getSerializedName() {
            return name().toLowerCase(java.util.Locale.ROOT);
        }
    }

    /** NONE; SHOWER and TAP = running water when on; FLUSH = sneak-click sound; BELL = a doorbell (ding-dong + a redstone pulse). */
    public enum Effect { NONE, SHOWER, TAP, FLUSH, BELL }

    /**
     * @param boxes   the shape when facing north, in pixels: {x1, y1, z1, x2, y2, z2} per box
     * @param seat    sitting height in blocks, or below 0 for no seat
     * @param slots   storage slots (0, 9, 18 or 27)
     * @param modes   states a click goes through (1 = nothing to switch, 2 = on/off, 4 = off + 3 channels)
     * @param light   light level when on
     */
    public record Spec(String id, double[][] boxes, double seat, int slots, int modes, int light, boolean redstone,
                       boolean links, Effect effect) {}

    public final Spec spec;
    private final Map<Direction, VoxelShape> shapes = new EnumMap<>(Direction.class);

    public FurnitureBlock(Properties properties, Spec spec) {
        super(properties);
        this.spec = spec;
        registerDefaultState(stateDefinition.any().setValue(FACING, Direction.NORTH).setValue(MODE, 0).setValue(LINK, Link.SINGLE));
        for (Direction d : Direction.Plane.HORIZONTAL) shapes.put(d, shape(spec.boxes(), d));
    }

    /** The boxes (drawn facing north) turned to face {@code d}. */
    static VoxelShape shape(double[][] boxes, Direction d) {
        VoxelShape s = Shapes.empty();
        for (double[] b : boxes) {
            if (b[1] >= 16 || b[4] <= b[1]) continue; // belongs to the other half of a tall piece
            double x1 = b[0], z1 = b[2], x2 = b[3], z2 = b[5];
            double[] r = switch (d) {
                case SOUTH -> new double[]{16 - x2, 16 - z2, 16 - x1, 16 - z1};
                case WEST -> new double[]{z1, 16 - x2, z2, 16 - x1};
                case EAST -> new double[]{16 - z2, x1, 16 - z1, x2};
                default -> new double[]{x1, z1, x2, z2};
            };
            s = Shapes.or(s, Block.box(r[0], b[1], r[1], r[2], Math.min(16, b[4]), r[3])); // tall pieces: the top half has its own shape
        }
        return s.isEmpty() ? Shapes.block() : s.optimize();
    }

    @Override
    protected void createBlockStateDefinition(StateDefinition.Builder<Block, BlockState> builder) {
        builder.add(FACING, MODE, LINK);
    }

    @Override
    public BlockState getStateForPlacement(BlockPlaceContext ctx) {
        BlockState s = defaultBlockState().setValue(FACING, ctx.getHorizontalDirection().getOpposite());
        if (spec.redstone() && ctx.getLevel().hasNeighborSignal(ctx.getClickedPos())) s = s.setValue(MODE, 1);
        return link(s, ctx.getLevel(), ctx.getClickedPos());
    }

    /** Sofas: which piece of a row this is, from the same sofas facing the same way on its left and right. */
    private BlockState link(BlockState s, LevelReader level, BlockPos pos) {
        if (!spec.links()) return s;
        Direction f = s.getValue(FACING);
        boolean left = same(level.getBlockState(pos.relative(f.getClockWise())), f);
        boolean right = same(level.getBlockState(pos.relative(f.getCounterClockWise())), f);
        return s.setValue(LINK, left && right ? Link.MIDDLE : left ? Link.RIGHT : right ? Link.LEFT : Link.SINGLE);
    }

    private boolean same(BlockState other, Direction f) {
        return other.getBlock() instanceof FurnitureBlock b && b.spec.links() && other.getValue(FACING) == f;
    }

    @Override
    protected BlockState updateShape(BlockState state, LevelReader level, ScheduledTickAccess ticks, BlockPos pos, Direction dir,
                                     BlockPos otherPos, BlockState other, RandomSource random) {
        return dir.getAxis().isHorizontal() ? link(state, level, pos) : state;
    }

    @Override
    protected VoxelShape getShape(BlockState state, BlockGetter level, BlockPos pos, CollisionContext ctx) {
        return shapes.get(state.getValue(FACING));
    }

    @Override
    protected InteractionResult useWithoutItem(BlockState state, Level level, BlockPos pos, Player player, BlockHitResult hit) {
        boolean sneak = player.isShiftKeyDown();
        if (spec.seat() >= 0 && !sneak) {
            if (!level.isClientSide()) SeatEntity.sit(level, pos, spec.seat(), player);
            return InteractionResult.SUCCESS;
        }
        if (spec.slots() > 0 && !(sneak && spec.modes() > 1)) {
            if (!level.isClientSide() && level.getBlockEntity(pos) instanceof FurnitureBlockEntity be) player.openMenu(be);
            return InteractionResult.SUCCESS;
        }
        if (spec.effect() == Effect.BELL) {
            if (state.getValue(MODE) > 0) return InteractionResult.SUCCESS;
            level.setBlock(pos, state.setValue(MODE, 1), Block.UPDATE_ALL);
            level.playSound(null, pos, SoundEvents.NOTE_BLOCK_BELL.value(), SoundSource.BLOCKS, 1f, 1.2f);
            if (level instanceof ServerLevel sl) sl.scheduleTick(pos, this, 20);
            return InteractionResult.SUCCESS;
        }
        if (spec.effect() == Effect.FLUSH) {
            level.playSound(player, pos, SoundEvents.BUCKET_EMPTY, SoundSource.BLOCKS, 1f, 0.8f);
            level.playSound(player, pos, SoundEvents.PLAYER_SPLASH, SoundSource.BLOCKS, 0.4f, 1.4f);
            return InteractionResult.SUCCESS;
        }
        if (spec.modes() > 1) {
            int next = (state.getValue(MODE) + 1) % spec.modes();
            level.setBlock(pos, state.setValue(MODE, next), Block.UPDATE_ALL);
            level.playSound(player, pos, toggleSound(next), SoundSource.BLOCKS, 0.5f, next == 0 ? 0.8f : 1.1f);
            return InteractionResult.SUCCESS;
        }
        return InteractionResult.PASS;
    }

    private SoundEvent toggleSound(int mode) {
        if (spec.effect() == Effect.SHOWER) return mode > 0 ? SoundEvents.BUCKET_EMPTY : SoundEvents.LEVER_CLICK;
        return SoundEvents.STONE_BUTTON_CLICK_ON;
    }

    @Override
    protected InteractionResult useItemOn(net.minecraft.world.item.ItemStack stack, BlockState state, Level level, BlockPos pos, Player player,
                                          net.minecraft.world.InteractionHand hand, BlockHitResult hit) {
        if (spec.effect() != Effect.TAP) return super.useItemOn(stack, state, level, pos, player, hand, hit);
        net.minecraft.world.item.ItemStack filled;
        if (stack.is(net.minecraft.world.item.Items.BUCKET)) filled = new net.minecraft.world.item.ItemStack(net.minecraft.world.item.Items.WATER_BUCKET);
        else if (stack.is(net.minecraft.world.item.Items.GLASS_BOTTLE)) {
            filled = net.minecraft.world.item.alchemy.PotionContents.createItemStack(net.minecraft.world.item.Items.POTION, net.minecraft.world.item.alchemy.Potions.WATER);
        } else return InteractionResult.TRY_WITH_EMPTY_HAND;
        if (!level.isClientSide()) player.setItemInHand(hand, net.minecraft.world.item.ItemUtils.createFilledResult(stack, player, filled));
        level.playSound(player, pos, stack.is(net.minecraft.world.item.Items.BUCKET) ? SoundEvents.BUCKET_FILL : SoundEvents.BOTTLE_FILL, SoundSource.BLOCKS, 1f, 1f);
        return InteractionResult.SUCCESS;
    }

    @Override
    protected void tick(BlockState state, ServerLevel level, BlockPos pos, RandomSource random) {
        if (spec.effect() == Effect.BELL && state.getValue(MODE) > 0) { // the "dong", and the pulse ends
            level.playSound(null, pos, SoundEvents.NOTE_BLOCK_BELL.value(), SoundSource.BLOCKS, 1f, 0.9f);
            level.setBlock(pos, state.setValue(MODE, 0), Block.UPDATE_ALL);
        }
    }

    @Override
    protected boolean isSignalSource(BlockState state) {
        return spec.effect() == Effect.BELL;
    }

    @Override
    protected int getSignal(BlockState state, BlockGetter level, BlockPos pos, Direction dir) {
        return spec.effect() == Effect.BELL && state.getValue(MODE) > 0 ? 15 : 0;
    }

    @Override
    protected void neighborChanged(BlockState state, Level level, BlockPos pos, Block block, @Nullable Orientation o, boolean moved) {
        if (!spec.redstone() || level.isClientSide()) return;
        boolean powered = level.hasNeighborSignal(pos);
        if (powered != state.getValue(MODE) > 0) level.setBlock(pos, state.setValue(MODE, powered ? 1 : 0), Block.UPDATE_CLIENTS);
    }

    @Override
    public void animateTick(BlockState state, Level level, BlockPos pos, RandomSource random) {
        if (spec.effect() == Effect.TAP && state.getValue(MODE) > 0) { // a thin stream from the tap
            level.addParticle(ParticleTypes.FALLING_WATER, pos.getX() + 0.5, pos.getY() + 1.05, pos.getZ() + 0.5, 0, 0, 0);
            return;
        }
        if (spec.effect() != Effect.SHOWER || state.getValue(MODE) == 0) return;
        for (int i = 0; i < 4; i++) { // water from the shower head down to the floor
            level.addParticle(ParticleTypes.FALLING_WATER, pos.getX() + 0.3 + random.nextDouble() * 0.4, pos.getY() + 1.6,
                    pos.getZ() + 0.3 + random.nextDouble() * 0.4, 0, 0, 0);
        }
        if (random.nextInt(4) == 0) level.addParticle(ParticleTypes.SPLASH, pos.getX() + 0.5, pos.getY() + 0.1, pos.getZ() + 0.5, 0, 0, 0);
        if (random.nextInt(20) == 0) {
            level.playLocalSound(pos.getX() + 0.5, pos.getY() + 0.5, pos.getZ() + 0.5, SoundEvents.WEATHER_RAIN, SoundSource.BLOCKS, 0.15f, 1.6f, false);
        }
    }

    @Override
    public @Nullable BlockEntity newBlockEntity(BlockPos pos, BlockState state) {
        return spec.slots() > 0 ? new FurnitureBlockEntity(pos, state) : null;
    }

    @Override
    protected BlockState rotate(BlockState state, Rotation rotation) {
        return state.setValue(FACING, rotation.rotate(state.getValue(FACING)));
    }

    @Override
    protected BlockState mirror(BlockState state, Mirror mirror) {
        return state.rotate(mirror.getRotation(state.getValue(FACING)));
    }
}
