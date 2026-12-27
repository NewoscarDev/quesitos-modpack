package quesitos.silla.mixin;

import net.magister.liberanimalium.chassis.FaunaBase;
import org.spongepowered.asm.mixin.*;
import org.spongepowered.asm.mixin.injection.*;
import org.spongepowered.asm.mixin.injection.callback.*;
import quesitos.silla.Silla;

import net.magister.liberanimalium.ride.render.RiderAnimator;
import net.magister.liberanimalium.ride.render.RiderPoseProfile;
import quesitos.silla.Turno;

@Mixin(value = RiderAnimator.class, remap = false)
public class PosturaMixin {
    @Inject(method = "seat", at = @At("RETURN"), cancellable = true, remap = false)
    private static void quesitos$asiento(FaunaBase d, CallbackInfoReturnable<RiderPoseProfile.Seat> cir) {
        if (!Turno.segundo) return;
        RiderPoseProfile.Seat s = cir.getReturnValue();
        cir.setReturnValue(new RiderPoseProfile.Seat(s.bone(), s.barebackBone(), s.x(), s.y() + (float) Silla.altura(d), s.z() + (float) Silla.ATRAS));
    }
}
