package nl.modernliving;

import nl.modernliving.platform.Registrar;
import nl.modernliving.registry.MLBlocks;
import nl.modernliving.registry.MLEntities;
import net.minecraft.core.Registry;
import net.minecraft.core.registries.Registries;
import net.minecraft.resources.Identifier;
import net.minecraft.resources.ResourceKey;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;

import java.util.List;

/** Loader-independent entry point: both the Fabric and the NeoForge side call into here. */
public final class ModernLiving {
    public static final String MOD_ID = "modernliving";
    public static final Logger LOGGER = LoggerFactory.getLogger("ModernLiving");

    private ModernLiving() {}

    public static Identifier id(String path) {
        return Identifier.fromNamespaceAndPath(MOD_ID, path);
    }

    /** Every registry we add to, in a safe order (Fabric runs them in this order; NeoForge per RegisterEvent). */
    public static final List<ResourceKey<? extends Registry<?>>> REGISTRIES = List.of(
            Registries.SOUND_EVENT, Registries.BLOCK, Registries.BLOCK_ENTITY_TYPE, Registries.ENTITY_TYPE, Registries.ITEM,
            Registries.CREATIVE_MODE_TAB);

    public static void register(ResourceKey<? extends Registry<?>> registry, Registrar r) {
        if (registry.equals(Registries.SOUND_EVENT)) MLBlocks.registerSounds(r);
        else if (registry.equals(Registries.BLOCK)) MLBlocks.registerBlocks(r);
        else if (registry.equals(Registries.BLOCK_ENTITY_TYPE)) MLBlocks.registerBlockEntities(r);
        else if (registry.equals(Registries.ENTITY_TYPE)) MLEntities.register(r);
        else if (registry.equals(Registries.ITEM)) MLBlocks.registerItems(r);
        else if (registry.equals(Registries.CREATIVE_MODE_TAB)) MLBlocks.registerTab(r);
    }
}
