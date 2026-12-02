package nl.modernliving.fabric;

import nl.modernliving.ModernLiving;
import nl.modernliving.platform.Registrar;
import net.fabricmc.api.ModInitializer;
import net.minecraft.core.Registry;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.resources.ResourceKey;

import java.util.function.Function;

public final class ModernLivingFabric implements ModInitializer {
    /** Fabric: straight into the registry. */
    private static final Registrar REGISTRAR = new Registrar() {
        @Override
        @SuppressWarnings("unchecked")
        public <T> T register(ResourceKey<? extends Registry<T>> registry, String name, Function<ResourceKey<T>, T> factory) {
            Registry<T> target = (Registry<T>) BuiltInRegistries.REGISTRY.getValue(registry.identifier());
            ResourceKey<T> key = ResourceKey.create(registry, ModernLiving.id(name));
            return Registry.register(target, key, factory.apply(key));
        }
    };

    @Override
    public void onInitialize() {
        for (var registry : ModernLiving.REGISTRIES) ModernLiving.register(registry, REGISTRAR);
        ModernLiving.LOGGER.info("Modern Living ready (Fabric)");
    }
}
