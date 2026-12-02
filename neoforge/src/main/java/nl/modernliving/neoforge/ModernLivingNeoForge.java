package nl.modernliving.neoforge;

import nl.modernliving.ModernLiving;
import nl.modernliving.platform.Registrar;
import nl.modernliving.registry.MLEntities;
import net.minecraft.client.renderer.entity.NoopRenderer;
import net.minecraft.core.Registry;
import net.minecraft.resources.ResourceKey;
import net.neoforged.api.distmarker.Dist;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.fml.common.Mod;
import net.neoforged.neoforge.client.event.EntityRenderersEvent;
import net.neoforged.neoforge.registries.RegisterEvent;

import java.util.function.Function;

@Mod(ModernLiving.MOD_ID)
public final class ModernLivingNeoForge {
    public ModernLivingNeoForge(IEventBus bus, Dist dist) {
        bus.addListener(RegisterEvent.class, ModernLivingNeoForge::register);
        if (dist.isClient()) Client.init(bus);
        ModernLiving.LOGGER.info("Modern Living ready (NeoForge)");
    }

    /** NeoForge: objects may only be made and registered inside the RegisterEvent of their own registry. */
    private static void register(RegisterEvent event) {
        Registrar registrar = new Registrar() {
            @Override
            public <T> T register(ResourceKey<? extends Registry<T>> registry, String name, Function<ResourceKey<T>, T> factory) {
                ResourceKey<T> key = ResourceKey.create(registry, ModernLiving.id(name));
                T value = factory.apply(key);
                event.register(registry, key.identifier(), () -> value);
                return value;
            }
        };
        for (var registry : ModernLiving.REGISTRIES) {
            if (event.getRegistryKey().equals(registry)) ModernLiving.register(registry, registrar);
        }
    }

    /** Client-only classes stay behind this nested class so a dedicated server never loads them. */
    private static final class Client {
        static void init(IEventBus bus) {
            bus.addListener(EntityRenderersEvent.RegisterRenderers.class, e -> e.registerEntityRenderer(MLEntities.SEAT, NoopRenderer::new));
        }
    }
}
