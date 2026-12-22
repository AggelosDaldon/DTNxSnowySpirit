package gr.daldon.dtnsnowy.mixin;

import doggytalents.client.entity.model.dog.DogModel;
import doggytalents.common.entity.Dog;
import doggytalents.api.anim.DogAnimation;
import gr.daldon.dtnsnowy.SledGait;
import gr.daldon.dtnsnowy.SledGaitMath;
import net.mehvahdjukaar.snowyspirit.common.entity.SledEntity;
import net.minecraft.client.model.geom.ModelPart;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Unique;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

/** Sled puller gait + original Rocky/Leon movable lower jaw. */
@Mixin(value = DogModel.class, remap = false)
public abstract class DogModelMixin {
    @Inject(method = "setupAnim(Ldoggytalents/common/entity/Dog;FFFFF)V",
            at = @At("RETURN"), remap = false)
    private void dtnSnowy$animate(Dog dog, float limbSwing, float limbSwingAmount, float age,
                                float yaw, float pitch, CallbackInfo ci) {
        DogModel model = (DogModel)(Object)this;
        boolean pulling = dog.m_20202_() instanceof SledEntity sled && sled.isMyPuller(dog);
        float speed = 0, open = 0;
        boolean showTongue = false;
        if (pulling && dog instanceof SledGait gait) {
            float partial = Math.max(0, Math.min(1, age-dog.f_19797_));
            speed = gait.dtnSnowy$speed(partial);
            float phase = gait.dtnSnowy$phase(partial);
            float hindOffset = SledGaitMath.hindOffset(speed);
            float halfTurn = (float)Math.PI;
            // Native DTN still handles all movement when the dog is not
            // pulling. A bounded walk/trot replaces only the sled pose.
            model.resetAllPose();
            boolean ownRig = model.searchForPartWithName("dtn_snowy_tongue").isPresent();
            dtnSnowy$stride(model.legFrontLeft, phase, speed, false, ownRig);
            dtnSnowy$stride(model.legFrontRight, phase+halfTurn, speed, false, ownRig);
            dtnSnowy$stride(model.legBackLeft, phase+hindOffset, speed, true, ownRig);
            dtnSnowy$stride(model.legBackRight, phase+hindOffset+halfTurn, speed, true, ownRig);
            model.head.f_104203_ += Math.max(-0.15f,Math.min(0.20f,pitch*0.008f));
            model.head.f_104204_ += Math.max(-0.21f,Math.min(0.21f,yaw*0.008f));
            // The tail has its own age-driven clock, independent of leg cadence.
            if (model.tail != null) {
                // Default DTN tail cuboids hang along +Y in model coordinates.
                // DTN clears the root's baked rotation on model initialization.
                // Rocky/Leon target the wolf's actual rearward pitch instead of
                // assuming the custom authored pitch survives resetAllPose().
                ModelPart realTail = model.searchForPartWithName("real_tail").orElse(null);
                float rest = model.tail.f_104203_ + (realTail == null ? 0f : realTail.f_104203_);
                model.tail.f_104203_ += SledGaitMath.tailLift(age, speed, rest, ownRig);
                model.tail.f_104204_ += SledGaitMath.tailWag(age,speed);
            }
            open = Math.min(0.32f,speed*2.7f);
            showTongue = open > 0.13f;
        } else {
            DogAnimation anim = dog.getAnim();
            float duration = Math.max(1, anim.getLengthTicks()*50.0f);
            float t = Math.max(0,Math.min(1,dog.animationManager.animationState.getAccumulatedTimeMillis()/duration));
            float pulse = (float)Math.sin(Math.PI * t);
            switch (anim.name()) {
                case "STRETCH": open = 0.72f*pulse; showTongue = open > 0.28f; break;
                case "HOWL": open = 0.62f*pulse; break;
                case "PLAY_WITH_MEH": case "GREET": case "BELLY_RUB":
                    open = 0.38f*pulse; showTongue = open > 0.16f; break;
                case "SNIFF_SNEEZE": open = 0.42f*pulse; break;
                case "PROTEST": open = 0.35f*pulse; break;
                default: break;
            }
        }
        // Scope mouth additions to our models (other DTN breeds keep
        // their independently-authored original mouth animations).
        ModelPart tongue = model.searchForPartWithName("dtn_snowy_tongue").orElse(null);
        if (tongue != null) {
            ModelPart jaw = model.searchForPartWithName("snout_lower").orElse(null);
            if (jaw != null) jaw.f_104203_ += open;
            tongue.f_104207_ = showTongue;
        }
    }
    @Unique private static void dtnSnowy$stride(ModelPart leg, float phase, float speed, boolean hind, boolean ownRig) {
        leg.f_104203_ += SledGaitMath.angle(phase,speed,hind);
        // All DTN breeds use the same leg roots. Use a smaller lift on unknown rigs.
        leg.f_104201_ -= SledGaitMath.lift(phase,speed,hind) * (ownRig ? 1f : 0.65f);
    }
}
