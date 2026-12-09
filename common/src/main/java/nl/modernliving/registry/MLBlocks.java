package nl.modernliving.registry;

import nl.modernliving.ModernLiving;
import nl.modernliving.block.ApplianceBlock;
import nl.modernliving.block.ApplianceBlockEntity;
import nl.modernliving.block.FurnitureBlock;
import nl.modernliving.block.FurnitureBlockEntity;
import nl.modernliving.block.GarageDoorBlock;
import nl.modernliving.block.ModernBedBlock;
import nl.modernliving.block.TallFurnitureBlock;
import nl.modernliving.platform.Registrar;
import net.minecraft.core.registries.Registries;
import net.minecraft.network.chat.Component;
import net.minecraft.world.item.BlockItem;
import net.minecraft.world.item.CreativeModeTab;
import net.minecraft.world.item.DyeColor;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.block.Block;
import net.minecraft.resources.ResourceKey;
import net.minecraft.world.level.block.sounds.BlockSoundSet;
import net.minecraft.world.level.block.sounds.BlockSoundSets;
import net.minecraft.world.level.block.entity.BlockEntityType;
import net.minecraft.world.level.block.state.BlockBehaviour;
import net.minecraft.world.level.block.state.properties.BlockStateProperties;
import net.minecraft.world.level.material.PushReaction;

import java.util.LinkedHashMap;
import java.util.Map;
import java.util.Set;
import java.util.stream.Collectors;

/** Every piece of furniture from {@link Catalog}: its block, its item, and the creative tab that lists them. */
public final class MLBlocks {
    public static final Map<String, Block> BLOCKS = new LinkedHashMap<>();
    public static final Map<String, Item> ITEMS = new LinkedHashMap<>();
    public static BlockEntityType<FurnitureBlockEntity> STORAGE_BE;
    public static BlockEntityType<ApplianceBlockEntity> APPLIANCE_BE;

    private MLBlocks() {}

    public static void registerSounds(Registrar r) {} // vanilla sounds cover everything for now

    public static void registerBlocks(Registrar r) {
        for (Catalog.Entry e : Catalog.ALL) {
            FurnitureBlock.Spec spec = e.spec();
            BLOCKS.put(e.id(), r.register(Registries.BLOCK, e.id(), key -> {
                BlockBehaviour.Properties p = BlockBehaviour.Properties.of().setId(key).noOcclusion().sound(sound(e.sound()))
                        .strength(e.kind().equals("garage") ? 3f : 1.5f).pushReaction(PushReaction.IMMOVEABLE);
                return switch (e.kind()) {
                    case "tall" -> new TallFurnitureBlock(p.lightLevel(s -> light(s, spec)), spec);
                    case "appliance" -> new ApplianceBlock(p.lightLevel(s -> s.getValue(BlockStateProperties.LIT) ? 10 : 0), spec.boxes());
                    case "bed" -> new ModernBedBlock(DyeColor.byName(e.color(), DyeColor.WHITE), p.strength(0.4f).pushReaction(PushReaction.POPPED));
                    case "garage" -> new GarageDoorBlock(p, spec);
                    default -> new FurnitureBlock(p.lightLevel(s -> light(s, spec)), spec);
                };
            }));
        }
    }

    private static int light(net.minecraft.world.level.block.state.BlockState s, FurnitureBlock.Spec spec) {
        return s.getValue(FurnitureBlock.MODE) > 0 ? spec.light() : 0;
    }

    private static ResourceKey<BlockSoundSet> sound(String name) {
        return switch (name) {
            case "wool" -> BlockSoundSets.WOOL;
            case "metal" -> BlockSoundSets.METAL;
            case "stone" -> BlockSoundSets.STONE;
            case "glass" -> BlockSoundSets.GLASS;
            case "grass" -> BlockSoundSets.GRASS;
            default -> BlockSoundSets.WOOD;
        };
    }

    @SuppressWarnings("unchecked")
    public static void registerBlockEntities(Registrar r) {
        Set<Block> storage = Catalog.ALL.stream().filter(e -> e.spec().slots() > 0).map(e -> BLOCKS.get(e.id())).collect(Collectors.toSet());
        Set<Block> appliances = Catalog.ALL.stream().filter(e -> e.kind().equals("appliance")).map(e -> BLOCKS.get(e.id())).collect(Collectors.toSet());
        STORAGE_BE = (BlockEntityType<FurnitureBlockEntity>) (BlockEntityType<?>) r.register(Registries.BLOCK_ENTITY_TYPE, "storage", key -> new BlockEntityType<>(FurnitureBlockEntity::new, storage));
        APPLIANCE_BE = (BlockEntityType<ApplianceBlockEntity>) (BlockEntityType<?>) r.register(Registries.BLOCK_ENTITY_TYPE, "appliance", key -> new BlockEntityType<>(ApplianceBlockEntity::new, appliances));
    }

    public static void registerItems(Registrar r) {
        for (Catalog.Entry e : Catalog.ALL) {
            Block block = BLOCKS.get(e.id());
            int stack = e.kind().equals("bed") ? 1 : 64;
            ITEMS.put(e.id(), r.register(Registries.ITEM, e.id(),
                    key -> new BlockItem(block, new Item.Properties().setId(key).useBlockDescriptionPrefix().stacksTo(stack))));
        }
    }

    public static void registerTab(Registrar r) {
        r.register(Registries.CREATIVE_MODE_TAB, "main", key -> CreativeModeTab.builder(CreativeModeTab.Row.TOP, 0)
                .title(Component.translatable("itemGroup." + ModernLiving.MOD_ID))
                .icon(() -> new ItemStack(ITEMS.get("sofa_charcoal")))
                .displayItems((params, out) -> ITEMS.values().forEach(out::accept))
                .build());
    }
}
