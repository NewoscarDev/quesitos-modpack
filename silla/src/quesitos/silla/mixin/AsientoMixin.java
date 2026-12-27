package quesitos.silla.mixin;

import net.magister.liberanimalium.chassis.FaunaBase;
import org.spongepowered.asm.mixin.*;
import org.spongepowered.asm.mixin.injection.*;
import org.spongepowered.asm.mixin.injection.callback.*;
import quesitos.silla.Silla;

import net.minecraft.world.entity.Entity;
import net.minecraft.world.phys.Vec3;

/** Sitio del segundo jinete en el mundo (el mismo en servidor y cliente): detras del primero. */
@Mixin(value = FaunaBase.class, remap = false)
public class AsientoMixin {
    @Inject(method = "m_19956_", at = @At("TAIL"), remap = false)
    private void quesitos$detras(Entity p, Entity.MoveFunction mover, CallbackInfo ci) {
        FaunaBase d = Silla.detras(p);
        if (d == null || (Object) this != d) return;
        Vec3 a = Silla.haciaAtras(0f, d.f_20883_);
        mover.m_20372_(p, p.m_20185_() + a.f_82479_, p.m_20186_() + Silla.altura(d), p.m_20189_() + a.f_82481_);
    }
}
