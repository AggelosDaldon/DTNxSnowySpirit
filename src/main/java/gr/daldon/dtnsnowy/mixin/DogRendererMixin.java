package gr.daldon.dtnsnowy.mixin;

import com.mojang.blaze3d.vertex.PoseStack;
import doggytalents.client.entity.render.DogRenderer;
import doggytalents.common.entity.Dog;
import net.mehvahdjukaar.snowyspirit.common.entity.SledEntity;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.world.entity.Entity;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Redirect;

@Mixin(value = DogRenderer.class, remap = false)
public abstract class DogRendererMixin {
    // DTN implements its own render path, so Snowy Spirit's vanilla renderer fix
    // does not reach it. Only the actual puller should use walking animation.
    @Redirect(method = "LivingEntityRenderer_render(Ldoggytalents/common/entity/Dog;FFLcom/mojang/blaze3d/vertex/PoseStack;Lnet/minecraft/client/renderer/MultiBufferSource;I)V",
              at = @At(value = "INVOKE", target = "Lnet/minecraft/world/entity/Entity;shouldRiderSit()Z", remap = false),
              remap = false)
    private boolean dtnSnowy$allowPullerWalk(Entity vehicle, Dog dog, float yaw,
                                           float partialTick, PoseStack pose,
                                           MultiBufferSource buffers, int light) {
        if (vehicle instanceof SledEntity sled && sled.isMyPuller(dog)) return false;
        return vehicle.shouldRiderSit();
    }
}
