package gr.daldon.dtnsnowy.mixin;

import com.mojang.blaze3d.vertex.PoseStack;
import doggytalents.DoggyAccessoryTypes;
import doggytalents.api.inferface.AbstractDog;
import doggytalents.api.registry.AccessoryInstance;
import doggytalents.client.entity.model.dog.DogModel;
import doggytalents.client.entity.render.layer.accessory.DefaultAccessoryRenderer;
import doggytalents.common.entity.Dog;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.resources.ResourceLocation;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Unique;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Redirect;

@Mixin(value = DefaultAccessoryRenderer.class, remap = false)
public abstract class CustomCollarMixin {
    @Unique private static ResourceLocation dtnSnowy$collar(Dog dog, AccessoryInstance accessory) {
        if (accessory.getAccessory().getType() != DoggyAccessoryTypes.COLLAR.get()) return null;
        String path = dog.getClientSkin().getPath().toString();
        if (path.equals("dtnxsnowyspirit:textures/entity/dog/rocky.png")
            || path.equals("dtnxsnowyspirit:textures/entity/dog/rocky"))
            return new ResourceLocation("dtnxsnowyspirit", "textures/entity/dog/rocky_collar.png");
        if (path.equals("dtnxsnowyspirit:textures/entity/dog/leon.png")
            || path.equals("dtnxsnowyspirit:textures/entity/dog/leon"))
            return new ResourceLocation("dtnxsnowyspirit", "textures/entity/dog/leon_collar.png");
        return null;
    }
    // DTN still handles dye colour, lighting, equipment and render pipeline.
    // Replace only the overlay model and UV texture for our two collars.
    @Redirect(method="renderNormalAccessory",
      at=@At(value="INVOKE",target="Ldoggytalents/client/entity/model/dog/DogModel;useDefaultModelForAccessories()Z",remap=false),remap=false)
    private boolean dtnSnowy$useFittedModel(DogModel model, PoseStack pose, MultiBufferSource buffer,
            int light, Dog dog, float limbSwing, float limbAmount, float partial, float age,
            float yaw, float pitch, AccessoryInstance accessory) {
        return dtnSnowy$collar(dog,accessory)==null && model.useDefaultModelForAccessories();
    }
    @Redirect(method="renderNormalAccessory",
      at=@At(value="INVOKE",target="Ldoggytalents/api/registry/AccessoryInstance;getModelTexture(Ldoggytalents/api/inferface/AbstractDog;)Lnet/minecraft/resources/ResourceLocation;",remap=false),remap=false)
    private ResourceLocation dtnSnowy$useFittedTexture(AccessoryInstance receiver, AbstractDog entity,
            PoseStack pose, MultiBufferSource buffer, int light, Dog dog,
            float limbSwing, float limbAmount, float partial, float age, float yaw,
            float pitch, AccessoryInstance accessory) {
        ResourceLocation texture=dtnSnowy$collar(dog,accessory);
        return texture != null ? texture : receiver.getModelTexture(entity);
    }
}
