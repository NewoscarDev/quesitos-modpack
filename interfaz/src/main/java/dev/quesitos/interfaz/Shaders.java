package dev.quesitos.interfaz;

import com.mojang.logging.LogUtils;
import net.minecraftforge.fml.ModList;
import net.minecraftforge.fml.loading.FMLPaths;

import java.nio.file.Files;
import java.nio.file.Path;
import java.util.Optional;

/** Deja elegido el shader del paquete, apagado, para que baste con pulsar su tecla. No toca el que haya elegido el jugador. */
final class Shaders {
    static void preparar() {
        if (!ModList.get().isLoaded("oculus")) return;
        try {
            Path carpeta = FMLPaths.GAMEDIR.get().resolve("shaderpacks"), nuestro;
            try (var d = Files.newDirectoryStream(carpeta, "ComplementaryReimagined_*.zip")) {
                var i = d.iterator();
                if (!i.hasNext()) return;
                nuestro = i.next();
            }
            // Por reflexión, para no necesitar Oculus al compilar.
            Object c = Class.forName("net.irisshaders.iris.Iris").getMethod("getIrisConfig").invoke(null);
            var elegido = (Optional<?>) c.getClass().getMethod("getShaderPackName").invoke(c);
            boolean ninguno = elegido.isEmpty();
            // Si el elegido sigue ahí, es cosa del jugador. Si ya no está, era una versión anterior del nuestro.
            if (!ninguno && (Files.exists(carpeta.resolve(elegido.get().toString())) || !elegido.get().toString().startsWith("ComplementaryReimagined_"))) return;
            c.getClass().getMethod("setShaderPackName", String.class).invoke(c, nuestro.getFileName().toString());
            if (ninguno) c.getClass().getMethod("setShadersEnabled", boolean.class).invoke(c, false);
            c.getClass().getMethod("save").invoke(c);
        } catch (Exception e) {
            LogUtils.getLogger().error("Quesitos: no se ha podido preparar el shader", e); // se puede elegir a mano con la O
        }
    }

    private Shaders() {}
}
