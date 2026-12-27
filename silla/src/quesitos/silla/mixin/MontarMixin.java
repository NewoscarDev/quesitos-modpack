package quesitos.silla.mixin;

import net.magister.liberanimalium.chassis.FaunaBase;
import org.spongepowered.asm.mixin.*;
import org.spongepowered.asm.mixin.injection.*;
import org.spongepowered.asm.mixin.injection.callback.*;
import quesitos.silla.Silla;

import net.magister.liberanimalium.chassis.component.interaction.RidingInteractionHandler;
import net.minecraft.ChatFormatting;
import net.minecraft.network.chat.Component;
import net.minecraft.world.*;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.player.Player;

/** Clic con la mano vacia en un dragon que ya lleva a su duenyo: sube de segundo jinete si hay dos sillas. */
@Mixin(value = RidingInteractionHandler.class, remap = false)
public class MontarMixin {
    @Inject(method = "handle", at = @At("HEAD"), cancellable = true, remap = false)
    private void quesitos$segundo(FaunaBase d, Player j, InteractionHand mano, CallbackInfoReturnable<InteractionResult> cir) {
        if (d.m_9236_().m_5776_() || d.m_20197_().size() != 1 || j.m_20202_() != null || j.m_6144_() || !d.handStack(j, mano).m_41619_()) return;
        Entity primero = d.m_20197_().get(0);
        if (primero == j || !(primero instanceof Player) || !d.m_21830_((LivingEntity) primero) || !d.m_21824_()) return;
        if (!Silla.tiene(d)) {
            j.m_5661_(Component.m_237113_("Este dragón necesita una segunda silla para llevarte").m_130940_(ChatFormatting.YELLOW), true);
            cir.setReturnValue(InteractionResult.CONSUME);
        } else if (d.canBeMountedBy(j)) cir.setReturnValue(j.m_20329_(d) ? InteractionResult.SUCCESS : InteractionResult.FAIL);
    }
}
