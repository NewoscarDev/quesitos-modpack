package quesitos.silla.mixin;

import net.magister.liberanimalium.chassis.FaunaBase;
import org.spongepowered.asm.mixin.*;
import org.spongepowered.asm.mixin.injection.*;
import org.spongepowered.asm.mixin.injection.callback.*;
import quesitos.silla.Silla;

import net.minecraft.client.Camera;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.level.BlockGetter;
import net.minecraft.world.phys.Vec3;

/** El motor pone la camara de cualquier jinete en el primer asiento: la del segundo va detras y algo mas alta. */
@Mixin(value = Camera.class, remap = false, priority = 2000)
public abstract class CamaraMixin {
    @Shadow(remap = false) protected abstract void m_90581_(Vec3 v);
    @Shadow(remap = false) public abstract Vec3 m_90583_();

    @Inject(method = "m_90575_", at = @At("RETURN"), remap = false)
    private void quesitos$detras(BlockGetter w, Entity e, boolean fuera, boolean espejo, float pt, CallbackInfo ci) {
        FaunaBase d = fuera ? null : Silla.detras(e);
        if (d != null) m_90581_(m_90583_().m_82549_(Silla.haciaAtras(d.m_5686_(pt), d.m_5675_(pt))).m_82520_(0, 0.25 + Silla.altura(d), 0));
    }
}
