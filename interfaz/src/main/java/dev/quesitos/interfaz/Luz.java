package dev.quesitos.interfaz;

import com.mojang.blaze3d.platform.InputConstants;
import com.mojang.logging.LogUtils;
import net.minecraft.ChatFormatting;
import net.minecraft.client.KeyMapping;
import net.minecraft.client.Minecraft;
import net.minecraft.client.OptionInstance;
import net.minecraft.network.chat.Component;
import net.minecraftforge.client.event.RegisterKeyMappingsEvent;
import net.minecraftforge.client.settings.KeyConflictContext;
import net.minecraftforge.common.MinecraftForge;
import net.minecraftforge.event.TickEvent;
import net.minecraftforge.fml.javafmlmod.FMLJavaModLoadingContext;

import java.lang.reflect.Field;
import java.lang.reflect.Modifier;
import java.util.Arrays;

/** Ver en la oscuridad con una tecla. El brillo solo sube mientras se dibuja, así nunca se guarda en los ajustes del jugador. */
final class Luz {
    // Sin tecla de fábrica: la pone teclas.txt, que respeta las que el jugador haya cambiado.
    private static final KeyMapping TECLA = new KeyMapping("key.quesitos.luz", KeyConflictContext.IN_GAME, InputConstants.UNKNOWN, "key.categories.quesitos");
    private static final double MAXIMA = 15;
    private static Field valor;
    private static boolean encendida;
    private static Object suya;

    static void iniciar() {
        // El único campo de la opción que cambia es su valor; escribirlo directo evita el tope de 1.
        valor = Arrays.stream(OptionInstance.class.getDeclaredFields()).filter(f -> f.getType() == Object.class && !Modifier.isFinal(f.getModifiers())).findFirst().orElseThrow();
        valor.setAccessible(true);
        FMLJavaModLoadingContext.get().getModEventBus().addListener((RegisterKeyMappingsEvent e) -> e.register(TECLA));
        MinecraftForge.EVENT_BUS.addListener(Luz::alPulsar);
        MinecraftForge.EVENT_BUS.addListener(Luz::alDibujar);
    }

    private static void alPulsar(TickEvent.ClientTickEvent e) {
        if (e.phase != TickEvent.Phase.END) return;
        while (TECLA.consumeClick()) {
            encendida = !encendida;
            var j = Minecraft.getInstance().player;
            if (j != null) j.displayClientMessage(Component.translatable(encendida ? "quesitos.luz.si" : "quesitos.luz.no").withStyle(encendida ? ChatFormatting.GOLD : ChatFormatting.GRAY), true);
        }
    }

    private static void alDibujar(TickEvent.RenderTickEvent e) {
        var brillo = Minecraft.getInstance().options.gamma();
        try {
            if (e.phase == TickEvent.Phase.START && encendida && suya == null) {
                suya = brillo.get();
                valor.set(brillo, MAXIMA);
            } else if (e.phase == TickEvent.Phase.END && suya != null) {
                valor.set(brillo, suya);
                suya = null;
            }
        } catch (IllegalAccessException x) {
            encendida = false;
            LogUtils.getLogger().error("Quesitos: no se ha podido cambiar la luz", x);
        }
    }

    private Luz() {}
}
