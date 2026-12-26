package dev.quesitos.interfaz;

import com.mojang.blaze3d.platform.GlStateManager;
import com.mojang.blaze3d.systems.RenderSystem;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.resources.ResourceLocation;

import java.io.BufferedReader;
import java.io.InputStreamReader;
import java.nio.charset.StandardCharsets;
import java.util.*;

/** Piezas creadas por arte/interfaz/interfaz.py. Las medidas van en unidades de la interfaz del juego. */
final class Dibujo {
    record Pieza(ResourceLocation imagen, float x, float y, float ancho, float alto, int px, int py) {}

    /** Suma la luz en vez de tapar: ilumina lo que ya está pintado. */
    static boolean suma;
    private static final Map<String, List<Pieza>> GRUPOS = new HashMap<>();
    private static final Map<String, Pieza> SUELTAS = new HashMap<>();

    static {
        try (var r = new BufferedReader(new InputStreamReader(Objects.requireNonNull(Dibujo.class.getResourceAsStream("/assets/" + Interfaz.ID + "/adornos.txt")), StandardCharsets.UTF_8))) {
            for (String l; (l = r.readLine()) != null; ) {
                String[] c = l.split(" ");
                if (c.length < 8) continue;
                var p = new Pieza(new ResourceLocation(Interfaz.ID, "textures/gui/" + c[1] + ".png"), Float.parseFloat(c[2]), Float.parseFloat(c[3]),
                        Float.parseFloat(c[4]), Float.parseFloat(c[5]), Integer.parseInt(c[6]), Integer.parseInt(c[7]));
                if (c[0].equals("medida")) SUELTAS.put(c[1], p); else GRUPOS.computeIfAbsent(c[0], k -> new ArrayList<>()).add(p);
            }
        } catch (Exception e) {
            throw new IllegalStateException("Falta adornos.txt", e);
        }
    }

    static Pieza pieza(String nombre) { return SUELTAS.get(nombre); }

    static void grupo(GuiGraphics g, String nombre, float x, float y) {
        for (Pieza p : GRUPOS.get(nombre)) imagen(g, p, x + p.x, y + p.y, p.ancho, p.alto, false);
    }

    static void imagen(GuiGraphics g, Pieza p, float x, float y, float ancho, float alto, boolean espejo) {
        trozo(g, p, x, y, ancho, alto, espejo ? p.px : 0, espejo ? -p.px : p.px);
    }

    /** Estira en horizontal sin deformar los extremos: dos puntas de {@code punta} píxeles y el centro recortado. */
    static void tabla(GuiGraphics g, Pieza p, float x, float y, float ancho, float alto, int punta) {
        float e = alto / p.py, lado = punta * e, centro = ancho - 2 * lado;
        int px = Math.max(1, Math.min(Math.round(centro / e), p.px - 2 * punta));
        trozo(g, p, x + lado, y, centro, alto, punta, px);
        trozo(g, p, x, y, lado, alto, 0, punta);
        trozo(g, p, x + ancho - lado, y, lado, alto, p.px - punta, punta);
    }

    private static void trozo(GuiGraphics g, Pieza p, float x, float y, float ancho, float alto, int u, int du) {
        RenderSystem.enableBlend();
        if (suma) RenderSystem.blendFunc(GlStateManager.SourceFactor.SRC_ALPHA, GlStateManager.DestFactor.ONE); else RenderSystem.defaultBlendFunc();
        int w = Math.abs(du);
        g.pose().pushPose();
        g.pose().translate(x, y, 0);
        g.pose().scale(ancho / w, alto / p.py, 1);
        g.blit(p.imagen, 0, 0, w, p.py, u, 0, du, p.py, p.px, p.py);
        g.pose().popPose();
    }

    private Dibujo() {}
}
