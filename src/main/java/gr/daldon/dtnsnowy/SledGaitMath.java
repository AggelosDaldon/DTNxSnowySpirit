package gr.daldon.dtnsnowy;

/** Pure client-animation math: physical sled velocity may greatly exceed a dog's cadence. */
public final class SledGaitMath {
    private SledGaitMath() {}
    public static final float TAU = (float)(Math.PI * 2.0);
    // 0.50 rad/tick at 20 TPS = 1.59 full stride cycles per second.
    public static final float MAX_PHASE_STEP = 0.50f;
    public static float filteredSpeed(float old, double distance) {
        // Ignore teleports, cap network catch-up bursts, smooth acceleration and stopping.
        float target = !Double.isFinite(distance) || distance < 0 || distance > 3.0 ? 0f : (float)Math.min(0.42, distance);
        float next = old + (target-old)*(target > old ? 0.28f : 0.34f);
        return next < 0.0015f ? 0 : next;
    }
    public static float phaseStep(float speed) {
        return Math.max(0, Math.min(MAX_PHASE_STEP, speed*3.0f));
    }
    private static float unit(float x) { return Math.max(0, Math.min(1, x)); }
    private static float smooth(float x) { x=unit(x); return x*x*(3-2*x); }
    public static float amplitude(float speed) {
        // Moderate swing, easing from standing into a trot.
        return 0.42f*smooth(speed/0.145f);
    }
    public static float hindOffset(float speed) {
        // Four-beat walk -> diagonal trot, blended rather than snapped.
        return (float)Math.PI*(0.5f+0.5f*smooth((speed-0.035f)/0.085f));
    }
    public static float angle(float phase, float speed, boolean hind) {
        return (float)Math.cos(phase)*amplitude(speed)*(hind ? 0.88f : 1f);
    }
    /** Independent tail clock: keeps the tail moving even at zero sled speed.
     * Fixed frequency prevents a phase jump when the sled accelerates/stops. */
    public static float tailWag(float age, float speed) {
        if (!Float.isFinite(age) || !Float.isFinite(speed)) return 0f;
        float spread = 0.24f + 0.20f*smooth(speed/0.145f);
        return (float)Math.sin(age*0.39)*spread;
    }
    /** Both original dogs use the same approximately 63-degree rearward
     * tail-root pitch as the default wolf while hitched. DTN normalizes the
     * root's initial rotation in correctInitalPose(), so a small additive lift
     * cannot preserve the authored angle after resetAllPose(). */
    public static float customTailPitch(float age, float speed) {
        if (!Float.isFinite(age) || !Float.isFinite(speed)) return 1.10f;
        return 1.10f + .055f*(float)Math.sin(age*.23f) + .065f*smooth(speed/.145f);
    }

    /** Return the correction from the actual current combined rest pitch.
     * For Rocky and Leon, target an absolute final angle regardless of reset.
     * Leave the previous conservative handling of all other breeds intact. */
    public static float tailLift(float age, float speed, float restPitch, boolean ownRig) {
        if (!Float.isFinite(age) || !Float.isFinite(speed) || !Float.isFinite(restPitch)) return 0;
        if (ownRig) return customTailPitch(age,speed)-restPitch;
        float raise = Math.max(0f, Math.min(1.13f, 1.10f-restPitch));
        return raise + .055f*(float)Math.sin(age*.23f) + .065f*smooth(speed/.145f);
    }
    public static float lift(float phase, float speed, boolean hind) {
        // A modest lift during swing and compensation during weight-bearing.
        // Small common root displacement works with DTN custom models too.
        float angle=angle(phase,speed,hind);
        float stance=(float)Math.max(0,-Math.sin(phase));
        float swing=(float)Math.max(0,Math.sin(phase));
        float ground=(float)Math.min(0.35,5.0*(1-Math.cos(angle)))*stance;
        return 0.28f*smooth(speed/0.145f)*swing-ground; // positive means lift up
    }
}
