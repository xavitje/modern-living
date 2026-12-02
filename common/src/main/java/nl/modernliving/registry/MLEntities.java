package nl.modernliving.registry;

import nl.modernliving.entity.SeatEntity;
import nl.modernliving.platform.Registrar;
import net.minecraft.core.registries.Registries;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.MobCategory;

public final class MLEntities {
    public static EntityType<SeatEntity> SEAT;

    private MLEntities() {}

    @SuppressWarnings("unchecked")
    public static void register(Registrar r) {
        SEAT = (EntityType<SeatEntity>) (EntityType<?>) r.register(Registries.ENTITY_TYPE, "seat",
                key -> EntityType.Builder.<SeatEntity>of(SeatEntity::new, MobCategory.MISC).sized(0.01f, 0.01f)
                        .noSummon().clientTrackingRange(8).build(key));
    }
}
