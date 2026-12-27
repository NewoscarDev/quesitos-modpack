package dev.quesitos.interfaz;

import com.mojang.logging.LogUtils;
import net.minecraft.Util;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.screens.ConnectScreen;
import net.minecraft.client.gui.screens.ReceivingLevelScreen;
import net.minecraft.network.chat.Component;
import net.minecraftforge.client.event.ScreenEvent;
import net.minecraftforge.common.MinecraftForge;
import net.minecraftforge.event.TickEvent;

/**
 * Al entrar al servidor el juego prepara las recetas de todos los mods y deja de responder entre 8 y 18 segundos. Si se hace clic
 * mientras tanto, Windows saca "no responde", y con ese aviso abierto el juego queda congelado de verdad.
 */
final class Entrada {
    private static final Component LINEA1 = Component.translatable("quesitos.entrada.1"), LINEA2 = Component.translatable("quesitos.entrada.2");
    private static boolean entrando;

    static void iniciar() {
        if (Util.getPlatform() == Util.OS.WINDOWS) try {
            com.sun.jna.NativeLibrary.getInstance("user32").getFunction("DisableProcessWindowsGhosting").invokeVoid(new Object[0]);
            LogUtils.getLogger().info("Quesitos: sin aviso de \"no responde\" durante las cargas");
        } catch (Throwable x) {
            LogUtils.getLogger().warn("Quesitos: no se ha podido quitar el aviso de \"no responde\"", x);
        }
        MinecraftForge.EVENT_BUS.addListener(Entrada::alDibujar);
        MinecraftForge.EVENT_BUS.addListener((TickEvent.ClientTickEvent e) -> { if (entrando && Minecraft.getInstance().screen == null) entrando = false; });
    }

    /** Solo al conectar: la misma pantalla de carga sale también al cambiar de dimensión. */
    private static void alDibujar(ScreenEvent.Render.Post e) {
        var s = e.getScreen();
        if (s instanceof ConnectScreen) entrando = true;
        else if (!(s instanceof ReceivingLevelScreen)) entrando = false;
        if (!entrando) return;
        var g = e.getGuiGraphics(); var letra = Minecraft.getInstance().font;
        int ancho = Math.max(letra.width(LINEA1), letra.width(LINEA2)) + 24, x = (s.width - ancho) / 2, y = s.height - 40;
        g.fill(x, y, x + ancho, y + 30, 0xD81C0E07);
        g.renderOutline(x, y, ancho, 30, 0xFFD08A3C);
        g.drawCenteredString(letra, LINEA1, s.width / 2, y + 5, 0xFFFFD65A);
        g.drawCenteredString(letra, LINEA2, s.width / 2, y + 17, 0xFFFFF6E0);
    }

    private Entrada() {}
}
