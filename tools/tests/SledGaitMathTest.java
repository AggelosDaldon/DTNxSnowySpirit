import gr.daldon.dtnsnowy.SledGaitMath;

public final class SledGaitMathTest {
    private static void check(boolean v, String message) { if (!v) throw new AssertionError(message); }
    public static void main(String[] args) {
        double[] distances = {0, 0.008, 0.035, 0.06, 0.12, 0.3, 0.6, 1, 2.9};
        for (double d : distances) {
            float speed=0;
            for (int i=0;i<60;i++) speed=SledGaitMath.filteredSpeed(speed,d);
            float delta=SledGaitMath.phaseStep(speed);
            check(delta>=0 && delta<=SledGaitMath.MAX_PHASE_STEP,"cadence must be capped");
            check(SledGaitMath.amplitude(speed)<=0.420001,"stride amplitude");
            System.out.printf("%.3f blocks/tick -> %.2f stride cycles/sec, %.1f deg max swing%n",d,20*delta/SledGaitMath.TAU,Math.toDegrees(SledGaitMath.amplitude(speed)));
            for (int i=0;i<72;i++) {
                float phase=SledGaitMath.TAU*i/72;
                for (boolean hind : new boolean[]{false,true}) {
                    float a=SledGaitMath.angle(phase,speed,hind), lift=SledGaitMath.lift(phase,speed,hind);
                    check(Float.isFinite(a)&&Float.isFinite(lift),"finite pose");
                    check(Math.abs(a)<=0.420001 && lift>=-0.351 && lift<=0.281,"bounded pose");
                }
            }
            for (int i=0;i<20;i++) speed=SledGaitMath.filteredSpeed(speed,0);
            check(speed==0 && SledGaitMath.amplitude(speed)==0 && SledGaitMath.phaseStep(speed)==0,"fade to stationary");
        }
        check(20*SledGaitMath.MAX_PHASE_STEP/SledGaitMath.TAU < 1.60f,"maximum cadence below 1.60 cycles/sec");
        check(SledGaitMath.filteredSpeed(0,100)==0,"teleport rejection");
        check(SledGaitMath.filteredSpeed(0,Double.NaN)==0,"invalid distance rejection");
        check(Math.abs(SledGaitMath.hindOffset(0)-(float)Math.PI*.5f)<.001,"four beat walk");
        check(Math.abs(SledGaitMath.hindOffset(.3f)-(float)Math.PI)<.001,"diagonal trot");
        check(Math.abs(SledGaitMath.tailWag(4,0)) > .23f,"idle hitched dog wags");
        for (int i=0;i<1000;i++) {
            float t=i/10f;
            float w=SledGaitMath.tailWag(t,.42f);
            check(Float.isFinite(w) && Math.abs(w)<=.440001f,"bounded tail swing");
            check(Math.abs(w-SledGaitMath.tailWag(t+.1f,.42f))<.018f,"smooth tail swing");
        }
        check(SledGaitMath.tailWag(Float.NaN,0)==0,"invalid age guard");
        for(int i=0;i<1000;i++) {
            float t=i/10f;
            float lift=SledGaitMath.tailLift(t,.42f,0,false);
            check(lift>1.0f && lift<1.28f,"default tail is lifted without extreme bend");
            for(float rest:new float[]{0f,.6283185f,1.134464f,1.3f,-.2f}) {
                float actual=rest+SledGaitMath.tailLift(t,.42f,rest,true);
                check(Math.abs(actual-SledGaitMath.customTailPitch(t,.42f))<.00001f,"custom tail pitch survives DTN reset");
                check(actual>1.0f && actual<1.28f,"custom tail points rearward and slightly downward");
                // Match the default wolf when the native root is reset to zero.
                check(Math.abs(actual-lift)<.00001f,"custom carriage matches the default wolf");
            }
            check(Math.abs(SledGaitMath.customTailPitch(t,.42f)-SledGaitMath.customTailPitch(t+.1f,.42f))<.002f,"smooth custom tail pitch");
        }
        check(SledGaitMath.tailLift(Float.NaN,0,0,false)==0,"invalid tail age");
        System.out.println("PASS");
    }
}
