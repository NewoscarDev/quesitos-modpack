package quesitos.silla.mixin;

import net.magister.liberanimalium.chassis.FaunaBase;
import org.spongepowered.asm.mixin.*;
import org.spongepowered.asm.mixin.injection.*;
import org.spongepowered.asm.mixin.injection.callback.*;
import quesitos.silla.Silla;

import net.magister.bookofdragons.entity.component.interaction.SaddleInteractionHandler;
import net.minecraft.ChatFormatting;
import net.minecraft.network.chat.Component;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.world.*;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.*;

/** Clic con una silla en un dragon tuyo que ya lleva una: le pone la segunda. */
@Mixin(value = SaddleInteractionHandler.class, remap = false)
public class PonerSillaMixin {
    @Inject(method = "handle", at = @At("HEAD"), cancellable = true, remap = false)
    private void quesitos$segunda(FaunaBase d, Player j, InteractionHand mano, CallbackInfoReturnable<InteractionResult> cir) {
        ItemStack s = j.m_21120_(mano);
        if (d.m_9236_().m_5776_() || !s.m_150930_(Items.f_42450_) || !d.m_21824_() || !d.m_6254_() || !d.m_21830_(j) || !d.supportsRiding() || d.refusesTack() || Silla.tiene(d)) return;
        s.m_41774_(1);
        Silla.poner(d, true);
        d.m_5496_(SoundEvents.f_12034_, 0.5f, 1f);
        j.m_5661_(Component.m_237113_("Segunda silla puesta: ya puede montar otra persona contigo").m_130940_(ChatFormatting.GOLD), true);
        cir.setReturnValue(InteractionResult.SUCCESS);
    }
}
