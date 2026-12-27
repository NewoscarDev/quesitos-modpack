package quesitos.silla;

import java.util.List;
import net.magister.liberanimalium.chassis.FaunaBase;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.phys.Vec3;
import net.minecraftforge.common.MinecraftForge;
import net.minecraftforge.event.entity.living.LivingAttackEvent;
import net.minecraftforge.event.entity.player.AttackEntityEvent;
import net.minecraftforge.fml.common.Mod;

/** Segunda silla para los dragones. La silla extra se guarda en los datos del propio dragon. */
@Mod("quesitossilla")
public class Silla {
    private static final String CLAVE = "QuesitosSegundaSilla";
    /** Bloques que separan al segundo jinete del primero. */
    public static final double ATRAS = 1.4;

    public Silla() {
        MinecraftForge.EVENT_BUS.addListener((AttackEntityEvent e) -> { if (juntos(e.getEntity(), e.getTarget())) e.setCanceled(true); });
        MinecraftForge.EVENT_BUS.addListener((LivingAttackEvent e) -> { if (juntos(e.getSource().m_7639_(), e.getEntity())) e.setCanceled(true); });
    }

    /** Dos jugadores montados en el mismo dragon: no se hacen danyo entre ellos. */
    private static boolean juntos(Entity a, Entity b) {
        return a instanceof Player && b instanceof Player && a != b && a.m_20202_() instanceof FaunaBase d && d == b.m_20202_();
    }

    public static boolean tiene(FaunaBase d) { return d.getPersistentData().m_128471_(CLAVE); }
    public static void poner(FaunaBase d, boolean si) { if (si) d.getPersistentData().m_128379_(CLAVE, true); else d.getPersistentData().m_128473_(CLAVE); }

    /** Cuanto sube el segundo asiento: el lomo de algunos dragones es mas alto que el cuello. */
    public static double altura(FaunaBase d) {
        return switch (EntityType.m_20613_(d.m_6095_()).m_135815_()) { case "monstrousnightmare" -> 1.1; case "whispering_death" -> 0.9; case "deadlynadder" -> 0.35; default -> 0; };
    }

    /** El dragon en el que va de segundo jinete, o null. */
    public static FaunaBase detras(Entity e) {
        if (!(e instanceof Player) || !(e.m_20202_() instanceof FaunaBase d)) return null;
        List<Entity> p = d.m_20197_();
        return p.size() > 1 && p.get(0) != e ? d : null;
    }

    /** Vector hacia la cola, segun hacia donde mira el dragon. */
    public static Vec3 haciaAtras(float pitch, float yaw) { return Vec3.m_82498_(pitch, yaw).m_82490_(-ATRAS); }
}
