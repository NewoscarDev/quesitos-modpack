package quesitos.mixin;

import net.minecraft.resources.ResourceLocation;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Pseudo;
import org.spongepowered.asm.mixin.Unique;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

/** Cambia el "[System]" y la cara de Steve de NewChat por los de Isla Mema. Si NewChat no esta, no hace nada. */
@Pseudo
@Mixin(targets = "dev.karim.newchat.client.NewChatClient", remap = false)
public class NewChatClientMixin {
    @Unique
    private static final ResourceLocation quesitos$DRAGON = new ResourceLocation("quesitostab", "textures/gui/dragon.png");

    @Inject(method = "roleName", at = @At("RETURN"), cancellable = true, remap = false, require = 0)
    private static void quesitos$prefix(CallbackInfoReturnable<String> cir) {
        String s = cir.getReturnValue();
        if (s != null && s.contains("[System]")) cir.setReturnValue("§6[Isla Mema] §r");
    }

    @Inject(method = "getPlayerSkin", at = @At("HEAD"), cancellable = true, remap = false, require = 0)
    private static void quesitos$avatar(String a, String b, CallbackInfoReturnable<ResourceLocation> cir) {
        if ("system".equals(a) || "system".equals(b)) cir.setReturnValue(quesitos$DRAGON);
    }
}
