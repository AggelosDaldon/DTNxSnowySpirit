package gr.daldon.dtnsnowy.mixin;

import doggytalents.common.entity.Dog;
import net.mehvahdjukaar.snowyspirit.common.entity.SledEntity;
import net.minecraft.world.entity.Entity;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

@Mixin(value = SledEntity.class, remap = false)
public abstract class SledMixin {
    @Inject(method = "tryConnectingPuller(Lnet/minecraft/world/entity/Entity;)Z",
            at = @At("RETURN"), remap = false)
    private void dtnSnowy$standForHarness(Entity puller, CallbackInfoReturnable<Boolean> cir) {
        if (Boolean.TRUE.equals(cir.getReturnValue()) && puller instanceof Dog dog
            && !dog.m_9236_().f_46443_) {
            dog.m_21839_(false);
            dog.setDogRestingState(Dog.RestingState.NONE);
            dog.resetTickTillRest();
            dog.m_21837_(false);
        }
    }
}
