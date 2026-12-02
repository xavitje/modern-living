package nl.modernliving.platform;

import net.minecraft.core.Registry;
import net.minecraft.resources.ResourceKey;

import java.util.function.Function;

/**
 * Registers one game object. Fabric writes straight into the registry, NeoForge only inside its RegisterEvent; the
 * object is made by {@code factory} at that moment (it gets its own key, which items and entity types need).
 */
public interface Registrar {
    <T> T register(ResourceKey<? extends Registry<T>> registry, String name, Function<ResourceKey<T>, T> factory);
}
