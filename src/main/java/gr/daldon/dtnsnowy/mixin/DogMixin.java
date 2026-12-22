package gr.daldon.dtnsnowy.mixin;

import doggytalents.api.inferface.AbstractDog;
import doggytalents.common.entity.Dog;
import net.mehvahdjukaar.snowyspirit.common.entity.SledEntity;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.Level;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Overwrite;
import org.spongepowered.asm.mixin.Unique;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;
import gr.daldon.dtnsnowy.SledGait;
import gr.daldon.dtnsnowy.SledGaitMath;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

@Mixin(value = Dog.class, remap = false)
public abstract class DogMixin extends AbstractDog implements SledGait {
    protected DogMixin(EntityType<?> type, Level level) { super(type, level); }


    @Unique private Entity dtnSnowy$lastSled;
    @Unique private double dtnSnowy$lastX, dtnSnowy$lastZ;
    @Unique private float dtnSnowy$gaitPhase, dtnSnowy$oldPhase, dtnSnowy$gaitSpeed, dtnSnowy$oldSpeed;

    @Inject(method = "m_8119_", at = @At("TAIL"), remap = false)
    private void dtnSnowy$updateSledGait(CallbackInfo ci) {
        if (!m_9236_().f_46443_) return;
        Entity vehicle = m_20202_();
        if (!(vehicle instanceof SledEntity sled) || !sled.isMyPuller(this)) {
            dtnSnowy$lastSled = null;
            dtnSnowy$oldPhase = dtnSnowy$gaitPhase = 0;
            dtnSnowy$oldSpeed = dtnSnowy$gaitSpeed = 0;
            return;
        }
        double x = sled.m_20185_(), z = sled.m_20189_();
        if (dtnSnowy$lastSled != sled) {
            dtnSnowy$lastSled = sled;
            dtnSnowy$lastX = x;
            dtnSnowy$lastZ = z;
        }
        double distance = Math.hypot(x-dtnSnowy$lastX, z-dtnSnowy$lastZ);
        dtnSnowy$lastX = x;
        dtnSnowy$lastZ = z;
        dtnSnowy$oldPhase = dtnSnowy$gaitPhase;
        dtnSnowy$oldSpeed = dtnSnowy$gaitSpeed;
        dtnSnowy$gaitSpeed = SledGaitMath.filteredSpeed(dtnSnowy$gaitSpeed,distance);
        dtnSnowy$gaitPhase += SledGaitMath.phaseStep(dtnSnowy$gaitSpeed);
        if (dtnSnowy$gaitPhase > 628.3185f) {
            dtnSnowy$gaitPhase -= 628.3185f;
            dtnSnowy$oldPhase -= 628.3185f;
        }
    }

    @Override public float dtnSnowy$phase(float partial) {
        return dtnSnowy$oldPhase+(dtnSnowy$gaitPhase-dtnSnowy$oldPhase)*partial;
    }
    @Override public float dtnSnowy$speed(float partial) {
        return dtnSnowy$oldSpeed+(dtnSnowy$gaitSpeed-dtnSnowy$oldSpeed)*partial;
    }

    /** @author Daldon
     * @reason Restore the vanilla lead interaction only for the dog's owner.
     */
    @Overwrite(remap = false)
    public boolean m_6573_(Player player) {
        return player != null && !isDefeated() && !m_20159_()
            && player.m_20148_().equals(m_21805_()) && super.m_6573_(player);
    }

    /** @author Daldon
     * @reason Preserve the real vanilla leash holder rather than reporting no leash.
     */
    @Overwrite(remap = false)
    public Entity m_21524_() {
        return super.m_21524_();
    }

    /** @author Daldon
     * @reason Restore vanilla leash state for Snowy Spirit's own interaction.
     */
    @Overwrite(remap = false)
    public boolean m_21523_() {
        return super.m_21523_();
    }

    /** @author Daldon
     * @reason Restore the vanilla leash assignment and synchronization.
     */
    @Overwrite(remap = false)
    public void m_21463_(Entity holder, boolean broadcast) {
        super.m_21463_(holder, broadcast);
    }

    // Snowy Spirit uses ordinary startRiding, even though its puller is in front.
    // Keep all of DTN's restrictions on other vehicles.
    @Inject(method = "requireRidingAuthorization(Lnet/minecraft/world/entity/Entity;)Z",
            at = @At("HEAD"), cancellable = true, remap = false)
    private void dtnSnowy$permitSled(Entity vehicle, CallbackInfoReturnable<Boolean> cir) {
        if (vehicle instanceof SledEntity) cir.setReturnValue(false);
    }

    // An owner can unhitch without destroying the sled. Other interactions remain DTN's.
    @Inject(method = "m_6071_(Lnet/minecraft/world/entity/player/Player;Lnet/minecraft/world/InteractionHand;)Lnet/minecraft/world/InteractionResult;",
            at = @At("HEAD"), cancellable = true, remap = false)
    private void dtnSnowy$unhitch(Player player, InteractionHand hand,
                                 CallbackInfoReturnable<InteractionResult> cir) {
        if (!player.m_6144_() || !player.m_21120_(hand).m_41619_()
            || !player.m_20148_().equals(m_21805_())) return;
        if (!(m_20202_() instanceof SledEntity sled) || !sled.isMyPuller(this)) return;
        if (!m_9236_().f_46443_) m_8127_();
        cir.setReturnValue(InteractionResult.m_19078_(m_9236_().f_46443_));
    }
}
