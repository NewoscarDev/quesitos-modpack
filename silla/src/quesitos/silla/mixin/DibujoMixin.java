package quesitos.silla.mixin;

import net.magister.liberanimalium.chassis.FaunaBase;
import org.spongepowered.asm.mixin.*;
import org.spongepowered.asm.mixin.injection.*;
import org.spongepowered.asm.mixin.injection.callback.*;
import quesitos.silla.Silla;

import com.mojang.blaze3d.vertex.PoseStack;
import net.minecraft.client.player.AbstractClientPlayer;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.entity.player.PlayerRenderer;
import quesitos.silla.Turno;

/** Marca, mientras se dibuja, si el jugador va de segundo; PosturaMixin mueve entonces el asiento. */
@Mixin(value = PlayerRenderer.class, remap = false, priority = 500)
public class DibujoMixin {
    @Inject(method = "m_7392_(Lnet/minecraft/client/player/AbstractClientPlayer;FFLcom/mojang/blaze3d/vertex/PoseStack;Lnet/minecraft/client/renderer/MultiBufferSource;I)V", at = @At("HEAD"), remap = false)
    private void quesitos$antes(AbstractClientPlayer j, float a, float b, PoseStack p, MultiBufferSource m, int luz, CallbackInfo ci) { Turno.segundo = Silla.detras(j) != null; }
    @Inject(method = "m_7392_(Lnet/minecraft/client/player/AbstractClientPlayer;FFLcom/mojang/blaze3d/vertex/PoseStack;Lnet/minecraft/client/renderer/MultiBufferSource;I)V", at = @At("RETURN"), remap = false)
    private void quesitos$despues(AbstractClientPlayer j, float a, float b, PoseStack p, MultiBufferSource m, int luz, CallbackInfo ci) { Turno.segundo = false; }
}
