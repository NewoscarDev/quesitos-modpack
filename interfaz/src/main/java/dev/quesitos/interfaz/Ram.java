package dev.quesitos.interfaz;

import com.mojang.logging.LogUtils;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.screens.AlertScreen;
import net.minecraft.client.gui.screens.ConfirmScreen;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.client.gui.screens.TitleScreen;
import net.minecraft.network.chat.Component;
import net.minecraftforge.common.MinecraftForge;
import net.minecraftforge.event.TickEvent;
import net.minecraftforge.fml.loading.FMLPaths;

import java.nio.file.*;

/** Ofrece la ventana de memoria (quesitos-ram.jar) a quien instaló Quesitos antes de que existiera. */
final class Ram {
    private static final Path JUEGO = FMLPaths.GAMEDIR.get(), PROGRAMA = JUEGO.resolve("quesitos-ram.jar"), ELECCION = JUEGO.resolve("config/quesitos-ram.txt");
    private static boolean preguntado;

    static void iniciar() {
        var padre = ProcessHandle.current().parent();
        if (System.getenv("QUESITOS_RAM") != null) {
            // El juego cuelga del programa de la memoria: si se pulsa "Matar" en Prism, solo muere ese, y el juego debe irse con él.
            padre.ifPresent(p -> p.onExit().thenRun(() -> Runtime.getRuntime().halt(1)));
            return;
        }
        String instancia = System.getenv("INST_DIR");   // solo existe si lo abre Prism
        if (instancia == null || padre.isEmpty() || !Files.exists(PROGRAMA) || rechazado()) return;
        long prism = padre.get().pid();
        MinecraftForge.EVENT_BUS.addListener((TickEvent.ClientTickEvent e) -> {
            var mc = Minecraft.getInstance();
            if (preguntado || mc.getOverlay() != null || !menu(mc.screen)) return;
            preguntado = true;
            Screen antes = mc.screen;
            mc.setScreen(new ConfirmScreen(si -> responder(si, antes, instancia, prism), texto("titulo"), texto("pregunta"), texto("si"), texto("no")));
        });
    }

    /** FancyMenu cambia la pantalla de título por la suya. */
    private static boolean menu(Screen s) { return s instanceof TitleScreen || s != null && s.getClass().getSimpleName().equals("CustomGuiBaseScreen"); }
    private static Component texto(String clave) { return Component.translatable("quesitos.ram." + clave); }
    private static boolean rechazado() { try { return Files.readString(ELECCION).trim().equals("no"); } catch (Exception x) { return false; } }

    private static void responder(boolean si, Screen menu, String instancia, long prism) {
        var mc = Minecraft.getInstance();
        try {
            if (!si) { Files.writeString(ELECCION, "no\n"); mc.setScreen(menu); return; }
            // Una copia, para no bloquear el original si hay que actualizarlo.
            Path copia = Files.createTempDirectory("quesitos").resolve("quesitos-ram.jar");
            Files.copy(PROGRAMA, copia);
            new ProcessBuilder(ProcessHandle.current().info().command().orElseThrow(), "-Xmx64m", "-jar", copia.toString(), "activar", instancia, Long.toString(prism))
                    .directory(copia.getParent().toFile()).redirectOutput(ProcessBuilder.Redirect.DISCARD).redirectError(ProcessBuilder.Redirect.DISCARD).start();
            mc.setScreen(new AlertScreen(mc::stop, texto("listo"), texto("cierra"), texto("cerrar"), false));
        } catch (Exception x) {
            LogUtils.getLogger().error("Quesitos: no se ha podido activar la ventana de memoria", x);
            mc.setScreen(new AlertScreen(() -> mc.setScreen(menu), texto("titulo"), texto("fallo"), texto("volver"), true));
        }
    }

    private Ram() {}
}
