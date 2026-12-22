#!/usr/bin/env python3
"""Build a thin production-SRG Forge addon. No game/mod classes are packaged.
The tiny compile-only contracts represent just the public JVM method signatures
used by the addon. They are intentionally not game implementations.
"""
from pathlib import Path
import shutil, subprocess, tempfile, zipfile
ROOT = Path(__file__).resolve().parent
STUBS = {
"net.minecraftforge.api.distmarker.Dist": "public enum Dist { CLIENT, DEDICATED_SERVER }",
"net.minecraftforge.eventbus.api.SubscribeEvent": "import java.lang.annotation.*; @Retention(RetentionPolicy.RUNTIME) @Target(ElementType.METHOD) public @interface SubscribeEvent {}",
"net.minecraft.resources.ResourceLocation": "public class ResourceLocation { public ResourceLocation(String namespace,String path){} }",
"doggytalents.api.events.RegisterDogSkinJsonPathEvent": "import net.minecraft.resources.ResourceLocation; public class RegisterDogSkinJsonPathEvent { public void register(ResourceLocation path){throw new UnsupportedOperationException();} }",
"net.minecraftforge.fml.common.Mod": """import java.lang.annotation.*; @Retention(RetentionPolicy.RUNTIME) @Target(ElementType.TYPE) public @interface Mod { String value(); @Retention(RetentionPolicy.RUNTIME) @Target(ElementType.TYPE) @interface EventBusSubscriber { String modid(); Bus bus(); net.minecraftforge.api.distmarker.Dist[] value(); enum Bus { FORGE, MOD } } }""",
"org.spongepowered.asm.mixin.Mixin": """import java.lang.annotation.*; @Retention(RetentionPolicy.CLASS) @Target(ElementType.TYPE) public @interface Mixin { Class<?>[] value(); boolean remap() default true; }""",
"org.spongepowered.asm.mixin.Overwrite": """import java.lang.annotation.*; @Retention(RetentionPolicy.RUNTIME) @Target(ElementType.METHOD) public @interface Overwrite { boolean remap() default true; }""",
"org.spongepowered.asm.mixin.injection.At": """import java.lang.annotation.*; @Retention(RetentionPolicy.RUNTIME) public @interface At { String value(); String target() default ""; boolean remap() default true; }""",
"org.spongepowered.asm.mixin.injection.Inject": """import java.lang.annotation.*; @Retention(RetentionPolicy.RUNTIME) @Target(ElementType.METHOD) public @interface Inject { String[] method(); At[] at(); boolean cancellable() default false; boolean remap() default true; }""",
"org.spongepowered.asm.mixin.injection.Redirect": """import java.lang.annotation.*; @Retention(RetentionPolicy.RUNTIME) @Target(ElementType.METHOD) public @interface Redirect { String[] method(); At at(); boolean remap() default true; int require() default -1; }""",
"org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable": """public class CallbackInfoReturnable<T> { public T getReturnValue(){throw new UnsupportedOperationException();} public void setReturnValue(T value){throw new UnsupportedOperationException();} }""",
"net.minecraft.world.level.Level": "public class Level { public boolean f_46443_; }",
"net.minecraft.world.entity.EntityType": "public class EntityType<T> {}",
"net.minecraft.world.entity.Entity": """import java.util.UUID; import net.minecraft.world.level.Level; public class Entity {
public UUID m_20148_(){throw new UnsupportedOperationException();}
public boolean m_6144_(){throw new UnsupportedOperationException();}
public boolean m_20159_(){throw new UnsupportedOperationException();}
public Entity m_20202_(){throw new UnsupportedOperationException();}
public Level m_9236_(){throw new UnsupportedOperationException();}
public void m_8127_(){throw new UnsupportedOperationException();}
public boolean shouldRiderSit(){throw new UnsupportedOperationException();}
}""",
"net.minecraft.world.entity.player.Player": """import net.minecraft.world.entity.Entity; import net.minecraft.world.InteractionHand; import net.minecraft.world.item.ItemStack; public class Player extends Entity { public ItemStack m_21120_(InteractionHand hand){throw new UnsupportedOperationException();} }""",
"net.minecraft.world.InteractionHand": "public enum InteractionHand { MAIN_HAND, OFF_HAND }",
"net.minecraft.world.InteractionResult": "public enum InteractionResult { SUCCESS, CONSUME; public static InteractionResult m_19078_(boolean client){throw new UnsupportedOperationException();} }",
"net.minecraft.world.item.ItemStack": "public class ItemStack { public boolean m_41619_(){throw new UnsupportedOperationException();} }",
"doggytalents.api.inferface.AbstractDog": """import java.util.UUID; import net.minecraft.world.entity.*; import net.minecraft.world.entity.player.Player; import net.minecraft.world.level.Level;
public abstract class AbstractDog extends Entity {
protected AbstractDog(EntityType<?> type, Level level) {}
public boolean isDefeated(){throw new UnsupportedOperationException();}
public UUID m_21805_(){throw new UnsupportedOperationException();}
public boolean m_6573_(Player p){throw new UnsupportedOperationException();}
public Entity m_21524_(){throw new UnsupportedOperationException();}
public boolean m_21523_(){throw new UnsupportedOperationException();}
public void m_21463_(Entity e,boolean b){throw new UnsupportedOperationException();}
}""",
"doggytalents.common.entity.Dog": """import doggytalents.api.inferface.AbstractDog; public class Dog extends AbstractDog {
public Dog(){super(null,null);}
public enum RestingState { NONE }
public void m_21839_(boolean v){throw new UnsupportedOperationException();}
public void m_21837_(boolean v){throw new UnsupportedOperationException();}
public void setDogRestingState(RestingState state){throw new UnsupportedOperationException();}
public void resetTickTillRest(){throw new UnsupportedOperationException();}
}""",
"doggytalents.client.entity.render.DogRenderer": "public class DogRenderer {}",
"net.mehvahdjukaar.snowyspirit.common.entity.SledEntity": """import net.minecraft.world.entity.Entity; public class SledEntity extends Entity { public boolean isMyPuller(Entity e){throw new UnsupportedOperationException();} }""",
"com.mojang.blaze3d.vertex.PoseStack": "public class PoseStack {}",
"net.minecraft.client.renderer.MultiBufferSource": "public interface MultiBufferSource {}",
}
def run(cmd): subprocess.run(cmd, check=True)
def write_stubs(root):
    for name, body in STUBS.items():
        path = root / (name.replace(".", "/") + ".java")
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("package " + name.rsplit(".", 1)[0] + ";\n" + body + "\n")
def main():
    javac = [shutil.which("javac")] if shutil.which("javac") else ["java", "-m", "jdk.compiler/com.sun.tools.javac.Main"]
    with tempfile.TemporaryDirectory() as tmp:
        tmp=Path(tmp); stubs=tmp/"stubs"; contracts=tmp/"contracts"; compiled=tmp/"compiled"
        contracts.mkdir(); compiled.mkdir(); write_stubs(stubs)
        run(javac + ["-source", "17", "-target", "17", "-proc:none", "-d", str(contracts)] + [str(p) for p in stubs.rglob("*.java")])
        run(javac + ["-source", "17", "-target", "17", "-proc:none", "-classpath", str(contracts), "-d", str(compiled)] + [str(p) for p in (ROOT/"src/main/java").rglob("*.java")])
        output=ROOT/"build/libs/DTNxSnowySpirit-1.20.1-0.2.1.jar"
        output.parent.mkdir(parents=True, exist_ok=True)
        with zipfile.ZipFile(output,"w",zipfile.ZIP_DEFLATED) as z:
            resource=ROOT/"src/main/resources"
            z.write(resource/"META-INF/MANIFEST.MF","META-INF/MANIFEST.MF")
            for p in sorted(resource.rglob("*")):
                if p.is_file() and p.name != "MANIFEST.MF": z.write(p,p.relative_to(resource).as_posix())
            for p in sorted(compiled.rglob("*.class")):
                assert p.relative_to(compiled).as_posix().startswith("gr/daldon/"), p
                assert int.from_bytes(p.read_bytes()[6:8],"big") == 61
                z.write(p,p.relative_to(compiled).as_posix())
        with zipfile.ZipFile(output) as z:
            assert z.testzip() is None
            assert len([n for n in z.namelist() if n.endswith(".class")]) == 5
        print(output)
if __name__ == "__main__": main()
