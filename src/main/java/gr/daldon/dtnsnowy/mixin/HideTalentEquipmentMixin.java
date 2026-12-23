package gr.daldon.dtnsnowy.mixin;

import com.mojang.blaze3d.vertex.PoseStack;
import doggytalents.client.entity.render.layer.FisherDogRenderer;
import doggytalents.client.entity.render.layer.PackPuppyRenderer;
import doggytalents.client.entity.render.layer.RescueDogRenderer;
import doggytalents.client.entity.render.layer.TorchDogRenderer;
import doggytalents.common.entity.Dog;
import net.minecraft.client.renderer.MultiBufferSource;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

/**
 * Hide only automatic talent equipment. The actual talents, inventories,
 * saved options, manually equipped accessories and collars are untouched.
 */
@Mixin(value = {FisherDogRenderer.class, PackPuppyRenderer.class,
                RescueDogRenderer.class, TorchDogRenderer.class}, remap = false)
public abstract class HideTalentEquipmentMixin {
    @Inject(method = "render(Lcom/mojang/blaze3d/vertex/PoseStack;Lnet/minecraft/client/renderer/MultiBufferSource;ILdoggytalents/common/entity/Dog;FFFFFF)V",
            at = @At("HEAD"), cancellable = true, remap = false)
    private void dtnSnowy$hideTalentEquipment(PoseStack pose, MultiBufferSource buffer,
            int light, Dog dog, float limbSwing, float limbAmount, float partialTick,
            float age, float yaw, float pitch, CallbackInfo ci) {
        ci.cancel();
    }
}
