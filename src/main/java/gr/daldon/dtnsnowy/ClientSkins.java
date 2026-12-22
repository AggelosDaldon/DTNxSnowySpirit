package gr.daldon.dtnsnowy;

import doggytalents.api.events.RegisterDogSkinJsonPathEvent;
import net.minecraft.resources.ResourceLocation;
import net.minecraftforge.api.distmarker.Dist;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.common.Mod;

/** Register additional resources through DTN's supported client API. */
@Mod.EventBusSubscriber(modid="dtnxsnowyspirit", bus=Mod.EventBusSubscriber.Bus.MOD, value=Dist.CLIENT)
public final class ClientSkins {
    private ClientSkins() {}
    @SubscribeEvent
    public static void registerSkinJson(RegisterDogSkinJsonPathEvent event) {
        event.register(new ResourceLocation("dtnxsnowyspirit", "textures/entity/dog/skin.json"));
    }
}
