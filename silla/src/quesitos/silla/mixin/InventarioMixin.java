package quesitos.silla.mixin;

import net.magister.liberanimalium.chassis.FaunaBase;
import org.spongepowered.asm.mixin.*;
import org.spongepowered.asm.mixin.injection.*;
import org.spongepowered.asm.mixin.injection.callback.*;
import quesitos.silla.Silla;

import net.magister.bookofdragons.entity.base.dragon.DragonBase;
import net.magister.bookofdragons.entity.component.InventoryComponent;
import net.minecraft.world.SimpleContainer;
import net.minecraft.world.item.Items;

/** La segunda silla cae al suelo cuando el dragon pierde la primera, muere o lo sueltan. */
@Mixin(value = InventoryComponent.class, remap = false)
public class InventarioMixin {
    @Shadow(remap = false) protected DragonBase dragon;
    @Shadow(remap = false) public SimpleContainer inventory;

    @Unique private void quesitos$soltar() {
        if (dragon.m_9236_().m_5776_() || !Silla.tiene(dragon)) return;
        Silla.poner(dragon, false);
        dragon.m_19998_(Items.f_42450_);
        if (dragon.m_20197_().size() > 1) dragon.m_20197_().get(1).m_8127_();
    }
    @Inject(method = {"dropSaddle", "dropEquipment"}, at = @At("HEAD"), remap = false)
    private void quesitos$cae(CallbackInfo ci) { quesitos$soltar(); }

    @Inject(method = "updateEquipment", at = @At("TAIL"), remap = false)
    private void quesitos$sinPrimera(CallbackInfo ci) {
        if (dragon.f_19797_ > 0 && inventory != null && inventory.m_8020_(0).m_41619_()) quesitos$soltar();   // f_19797_ = 0 mientras carga
    }
}
