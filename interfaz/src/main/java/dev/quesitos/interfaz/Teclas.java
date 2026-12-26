package dev.quesitos.interfaz;

import com.mojang.blaze3d.platform.InputConstants;
import com.mojang.logging.LogUtils;
import net.minecraft.client.KeyMapping;
import net.minecraft.client.Minecraft;
import net.minecraftforge.client.settings.KeyModifier;
import net.minecraftforge.fml.loading.FMLPaths;

import java.io.InputStream;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.*;

/** Reparte las teclas de todos los mods para que no se pisen, sin tocar las que el jugador haya cambiado. */
final class Teclas {
    private static final String TECLADO = "key.keyboard.";

    static void aplicar() {
        try {
            repartir();
        } catch (Exception e) {
            LogUtils.getLogger().error("Quesitos: no se han podido repartir las teclas", e); // se juega igual con las de siempre
        }
    }

    private static void repartir() throws Exception {
        Path nota = FMLPaths.CONFIGDIR.get().resolve("quesitos-teclas.txt");
        Map<String, String> puestas = Files.exists(nota) ? leer(Files.readString(nota)) : new TreeMap<>();
        Map<String, String> quiero;
        try (InputStream r = Objects.requireNonNull(Teclas.class.getResourceAsStream("/assets/" + Interfaz.ID + "/teclas.txt"))) {
            quiero = leer(new String(r.readAllBytes(), StandardCharsets.UTF_8));
        }
        var opciones = Minecraft.getInstance().options;
        List<KeyMapping> cambiadas = new ArrayList<>(), propias = new ArrayList<>();
        boolean nuevo = false;
        for (KeyMapping k : opciones.keyMappings) {
            String t = quiero.get(k.getName()), antes = puestas.get(k.getName());
            boolean sinTocar = k.isDefault() || (antes != null && k.getKeyModifier() == KeyModifier.NONE && k.getKey().getName().equals(TECLADO + antes));
            if (!sinTocar) propias.add(k);
            if (t == null || t.equals(antes)) continue;
            nuevo = true;
            puestas.put(k.getName(), t);
            if (sinTocar) { poner(k, t); cambiadas.add(k); }
        }
        if (!nuevo) return;
        // Si el jugador ya usaba esa tecla para otra cosa, manda la suya.
        for (KeyMapping k : cambiadas) if (!k.isUnbound() && propias.stream().anyMatch(k::same)) poner(k, "unknown");
        KeyMapping.resetMapping();
        opciones.save();
        var texto = new StringBuilder("# Teclas que ya ha puesto Quesitos. Puedes cambiarlas en Opciones > Controles.\n");
        puestas.forEach((a, b) -> texto.append(a).append(' ').append(b).append('\n'));
        Files.writeString(nota, texto);
    }

    private static void poner(KeyMapping k, String tecla) { k.setKeyModifierAndCode(KeyModifier.NONE, InputConstants.getKey(TECLADO + tecla)); }

    private static Map<String, String> leer(String texto) {
        Map<String, String> m = new TreeMap<>();
        for (String l : texto.split("\\R")) { String[] c = l.trim().split(" "); if (c.length == 2 && !l.startsWith("#")) m.put(c[0], c[1]); }
        return m;
    }

    private Teclas() {}
}
