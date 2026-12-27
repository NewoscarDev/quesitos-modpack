package dev.quesitos.interfaz;

import com.mojang.blaze3d.systems.RenderSystem;
import net.minecraft.Util;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.Font;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.gui.components.AbstractButton;
import net.minecraft.client.gui.components.AbstractWidget;
import net.minecraft.client.gui.components.StringWidget;
import net.minecraft.client.gui.screens.PauseScreen;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.client.gui.screens.inventory.*;
import net.minecraft.client.gui.screens.recipebook.RecipeUpdateListener;
import net.minecraft.network.chat.Component;
import net.minecraft.server.packs.PackType;
import net.minecraft.server.packs.repository.Pack;
import net.minecraft.server.packs.repository.PackSource;
import net.minecraftforge.client.event.ContainerScreenEvent;
import net.minecraftforge.client.event.ScreenEvent;
import net.minecraftforge.common.MinecraftForge;
import net.minecraftforge.event.AddPackFindersEvent;
import net.minecraftforge.eventbus.api.EventPriority;
import net.minecraftforge.fml.ModList;
import net.minecraftforge.fml.javafmlmod.FMLJavaModLoadingContext;
import net.minecraftforge.fml.util.ObfuscationReflectionHelper;
import net.minecraftforge.resource.PathPackResources;

import java.util.*;

/** Solo pinta: no toca objetos, casillas ni lo que hacen los botones. */
final class Pantallas {
    private static boolean repartidas;
    private static final int CREMA = 0xFFFFF6E0, ORO = 0xFFFFE9A8, GRIS = 0xFFA0A0A0, FUERA = -9999;
    private static final Component FABRICAR = Component.translatable("container.crafting");
    @SuppressWarnings({"unchecked", "rawtypes"})
    private static final Class<AbstractContainerScreen<?>> CLASE = (Class) AbstractContainerScreen.class;
    private static final Map<AbstractWidget, float[]> CRECE = new WeakHashMap<>();

    static void iniciar() {
        FMLJavaModLoadingContext.get().getModEventBus().addListener(Pantallas::paquete);
        var bus = MinecraftForge.EVENT_BUS;
        bus.addListener(EventPriority.LOWEST, Pantallas::alAbrir);
        bus.addListener(Pantallas::antes);
        bus.addListener(Pantallas::fondo);
        bus.addListener(Pantallas::letreros);
        bus.addListener(EventPriority.LOWEST, Pantallas::encima);
    }

    /** Las imágenes que sustituyen a las del juego y a las de otros mods; siempre activas y por encima. */
    private static void paquete(AddPackFindersEvent e) {
        if (e.getPackType() != PackType.CLIENT_RESOURCES) return;
        var ruta = ModList.get().getModFileById(Interfaz.ID).getFile().findResource("paquete");
        var pack = Pack.readMetaAndCreate(Interfaz.ID, Component.literal("Quesitos"), true, id -> new PathPackResources(id, true, ruta),
                PackType.CLIENT_RESOURCES, Pack.Position.TOP, PackSource.BUILT_IN);
        if (pack != null) e.addRepositorySource(c -> c.accept(pack));
    }

    /** Exactas: otros mods heredan de estas pantallas con otra forma. */
    private static boolean inventario(Screen s) { return s.getClass() == InventoryScreen.class; }
    private static boolean cofre(Screen s) { return s.getClass() == ContainerScreen.class; }
    /** Mesa de trabajo, hornos y demás bancos: a cada pantalla, sus adornos. */
    private static final Map<Class<?>, String> BANCOS = Map.of(CraftingScreen.class, "mesa", StonecutterScreen.class, "mesa", GrindstoneScreen.class, "mesa",
            CartographyTableScreen.class, "mesa", FurnaceScreen.class, "horno", BlastFurnaceScreen.class, "horno", SmokerScreen.class, "horno");
    private static boolean banco(Screen s) { return BANCOS.containsKey(s.getClass()); }
    private static boolean nuestra(Screen s) { return inventario(s) || cofre(s) || banco(s); }

    /** El juego escribe los letreros en gris oscuro, que no se lee sobre madera: se apartan y los escribe este mod. */
    private static void alAbrir(ScreenEvent.Init.Post e) {
        if (!repartidas) { repartidas = true; Teclas.aplicar(); Shaders.preparar(); }
        if (e.getScreen().getClass() == PauseScreen.class) juntar(e.getScreen());
        if (!nuestra(e.getScreen())) return;
        var s = (AbstractContainerScreen<?>) e.getScreen();
        ObfuscationReflectionHelper.setPrivateValue(AbstractContainerScreen.class, s, FUERA, "f_97729_"); // titleLabelY
        ObfuscationReflectionHelper.setPrivateValue(AbstractContainerScreen.class, s, FUERA, "f_97731_"); // inventoryLabelY
    }

    /** Baja el letrero y Picture Mode hasta los botones, para que vaya todo seguido como en el boceto. */
    private static void juntar(Screen s) {
        int arriba = Integer.MAX_VALUE;
        for (var h : s.children()) if (h instanceof AbstractButton b && b.getWidth() >= 180) arriba = Math.min(arriba, b.getY());
        if (arriba == Integer.MAX_VALUE) return;
        for (var h : s.children()) if (h instanceof AbstractWidget w) {
            if (w instanceof StringWidget) w.setY(Math.max(w.getY(), arriba - 24));
            else if (w instanceof AbstractButton && w.getY() < 20 && Math.abs(w.getX() + w.getWidth() / 2 - s.width / 2) < 3) w.setY(Math.max(w.getY(), arriba - 55));
        }
    }

    private static boolean es(AbstractWidget w, String clase) { return w.getClass().getName().equals(clase); }
    private static boolean aether(AbstractWidget w) { return es(w, "com.aetherteam.aether.client.gui.component.inventory.AccessoryButton"); }
    /** Los botones de Sort OG son botones corrientes: se reconocen por su flecha. */
    private static boolean ordena(AbstractWidget w) { return w.getWidth() == 10 && w.getHeight() == 10 && w.getMessage().getString().equals("\u2195"); }

    /** El botón de accesorios del Aether pasa a ser el del dragón: mismo botón, más grande y en su sitio del boceto. */
    private static void colocar(AbstractWidget b, AbstractContainerScreen<?> s) {
        b.visible = true;
        b.setWidth(20);
        b.setHeight(18);
        b.setPosition(s.getGuiLeft() + 148, s.getGuiTop() + 53);
    }

    /** El Aether recoloca su botón cada vez que lo pinta; oculto no lo pinta, y se vuelve a mostrar después. */
    private static void antes(ScreenEvent.Render.Pre e) {
        if (inventario(e.getScreen())) for (var h : e.getScreen().children()) if (h instanceof AbstractButton b && aether(b)) b.visible = false;
    }

    private static void orla(GuiGraphics g, AbstractWidget b) {
        int x = b.getX(), y = b.getY(), w = b.getWidth(), h = b.getHeight();
        g.renderOutline(x - 1, y - 1, w + 2, h + 2, 0xFFD08A3C);
        g.renderOutline(x - 2, y - 2, w + 4, h + 4, 0xFF1C0E07);
    }

    private static void fondo(ContainerScreenEvent.Render.Background e) {
        var s = e.getContainerScreen();
        var g = e.getGuiGraphics();
        int x = s.getGuiLeft(), y = s.getGuiTop();
        if (inventario(s)) Dibujo.grupo(g, "inventario", x, y);
        else if (cofre(s)) {
            Dibujo.grupo(g, "cofre", x, y);
            Dibujo.grupo(g, "cofre-abajo", x, y + s.getYSize() - 166);
            Dibujo.tabla(g, Dibujo.pieza("placa"), x, y - 3, letra().width(titulo(s)) + 20, 18, 30);
        } else if (banco(s)) {
            var p = Dibujo.pieza("placa");
            Dibujo.tabla(g, p, x + placa(s), y - 4, letra().width(titulo(s)) + 22, 17, 30);
            Dibujo.tabla(g, p, x - 1, y + 70.6f, letra().width(mochila()) + 18, 12.2f, 30);
            Dibujo.grupo(g, BANCOS.get(s.getClass()), x, y);
        }
        libro(s, g);
    }

    /** El letrero del horno va centrado; los demás, a la izquierda. */
    private static int placa(Screen s) { return BANCOS.get(s.getClass()).equals("horno") ? (176 - letra().width(titulo(s)) - 22) / 2 : 7; }
    private static Component mochila() { return Minecraft.getInstance().player.getInventory().getDisplayName(); }

    /** Adornos del libro de recetas. Se pinta a 100 de altura; con la ventana estrecha tapa el panel y va sin ellos. */
    private static void libro(AbstractContainerScreen<?> s, GuiGraphics g) {
        if (s.width < 379 || !(s instanceof RecipeUpdateListener r) || !nuestra(s) || !r.getRecipeBookComponent().isVisible()) return;
        g.pose().pushPose(); g.pose().translate(0, 0, 101);
        Dibujo.grupo(g, "libro", (s.width - 147) / 2 - 86, (s.height - 166) / 2);
        g.pose().popPose();
    }

    private static void letreros(ContainerScreenEvent.Render.Foreground e) {
        var s = e.getContainerScreen();
        var g = e.getGuiGraphics();
        if (inventario(s)) g.drawString(letra(), s.getTitle(), 97, 7, CREMA, true);
        else if (cofre(s)) {
            g.drawString(letra(), titulo(s), 10, 2, CREMA, true);
            g.drawString(letra(), mochila(), 9, s.getYSize() - 94, CREMA, true);
        } else if (banco(s)) {
            g.drawString(letra(), titulo(s), placa(s) + 11, 1, CREMA, true);
            g.drawString(letra(), mochila(), 8, 73, CREMA, true);
        }
        else if (s.getClass().getName().startsWith("top.theillusivec4.curios.client.gui.CuriosScreen")) g.drawString(letra(), FABRICAR, 97, 6, CREMA, true);
        else if (es(s, "lain.mods.cos.impl.client.gui.GuiCosArmorInventory")) {
            int x = ObfuscationReflectionHelper.<Integer, AbstractContainerScreen<?>>getPrivateValue(CLASE, s, "f_97728_"); // titleLabelX
            int y = ObfuscationReflectionHelper.<Integer, AbstractContainerScreen<?>>getPrivateValue(CLASE, s, "f_97729_");
            g.drawString(letra(), FABRICAR, x, y, CREMA, true);
        }
    }

    /** Curios y la armadura cosmética escriben en oscuro sobre el mismo panel: se repasa encima en claro. */
    private static boolean es(Screen s, String clase) { return s.getClass().getName().equals(clase); }
    private static String titulo(Screen s) { return letra().plainSubstrByWidth(s.getTitle().getString(), 130); }
    private static Font letra() { return Minecraft.getInstance().font; }

    private static void encima(ScreenEvent.Render.Post e) {
        var s = e.getScreen();
        var g = e.getGuiGraphics();
        if (nuestra(s)) {
            RenderSystem.enableDepthTest();
            for (var h : s.children()) if (h instanceof AbstractButton b) {
                if (b.visible && ordena(b)) boton(g, b, "ordenar", 0, 10);
                else if (b.visible && es(b, "doggytalents.client.screen.widget.DogInventoryButton")) orla(g, b);
                else if (aether(b) && inventario(s)) {
                    colocar(b, (AbstractContainerScreen<?>) s);
                    boton(g, b, "escudo", 0, 10);
                    if (b.isMouseOver(e.getMouseX(), e.getMouseY())) g.renderTooltip(letra(), Component.literal("Accesorios del Aether"), e.getMouseX(), e.getMouseY());
                }
            }
        } else if (s.getClass() == PauseScreen.class) pausa(s, g);
    }

    private static void pausa(Screen s, GuiGraphics g) {
        RenderSystem.enableDepthTest();
        List<AbstractButton> anchos = new ArrayList<>(), medios = new ArrayList<>();
        int titulo = Integer.MAX_VALUE;
        for (var h : s.children()) if (h instanceof StringWidget t && t.visible) {
            titulo = t.getY();
            float w = letra().width(t.getMessage()) + 26, x = (s.width - w) / 2, y = t.getY() - 5;
            g.pose().pushPose(); g.pose().translate(0, 0, 10);
            Dibujo.tabla(g, Dibujo.pieza("placa"), x, y, w, 18, 30);
            g.drawCenteredString(letra(), t.getMessage(), s.width / 2, t.getY(), CREMA);
            puntas(g, x, w, y + 9);
            g.pose().popPose();
        }
        for (var h : s.children()) if (h instanceof AbstractButton b && b.visible && b.getHeight() == 20) {
            if (b.getWidth() >= 60) {
                boton(g, b, "boton", 36, 10);
                if (b.getY() + 20 <= titulo && Math.abs(b.getX() + b.getWidth() / 2 - s.width / 2) < 3) { g.pose().pushPose(); g.pose().translate(0, 0, 10); puntas(g, b.getX(), b.getWidth(), b.getY() + 10); g.pose().popPose(); }
                else if (b.getWidth() >= 180) anchos.add(b); else medios.add(b);
            } else if (b.getClass().getName().startsWith("com.simibubi.create.")) boton(g, b, "cara", 0, 200);
        }
        // Hojas: en el primer botón ancho, en el penúltimo y en el primero de la derecha, como en el boceto.
        anchos.sort(Comparator.comparingInt(AbstractWidget::getY));
        medios.sort(Comparator.comparingInt((AbstractButton b) -> b.getY()).thenComparingInt(b -> -b.getX()));
        g.pose().pushPose(); g.pose().translate(0, 0, 30);
        if (!anchos.isEmpty()) { var b = anchos.get(0); hoja(g, "enredadera-a", b.getX() - 7, b.getY() - 7); hoja(g, "enredadera-b", b.getX() + b.getWidth() - 21, b.getY() - 5); }
        if (anchos.size() > 2) { var b = anchos.get(anchos.size() - 2); hoja(g, "enredadera-c", b.getX() - 6, b.getY() - 3); hoja(g, "enredadera-d", b.getX() + b.getWidth() - 16, b.getY() + 2); }
        if (!medios.isEmpty()) { var b = medios.get(0); hoja(g, "enredadera-e", b.getX() + b.getWidth() - 14, b.getY() + 7); }
        g.pose().popPose();
    }

    private static void hoja(GuiGraphics g, String n, float x, float y) { var p = Dibujo.pieza(n); Dibujo.imagen(g, p, x, y, p.ancho(), p.alto(), false); }

    private static void puntas(GuiGraphics g, float x, float w, float centro) {
        var p = Dibujo.pieza("punta");
        Dibujo.imagen(g, p, x - p.ancho() - 1, centro - p.alto() / 2, p.ancho(), p.alto(), false);
        Dibujo.imagen(g, p, x + w + 1, centro - p.alto() / 2, p.ancho(), p.alto(), true);
    }

    /** Repinta un botón encima del suyo. Al pasar el ratón crece un poco y se ilumina. */
    private static void boton(GuiGraphics g, AbstractButton b, String nombre, int punta, float z) {
        boolean dentro = b.active && b.isHoveredOrFocused();
        float[] c = CRECE.computeIfAbsent(b, k -> new float[]{0, Util.getMillis()});
        long ahora = Util.getMillis();
        float paso = Math.min(1, (ahora - c[1]) / 60f);
        c[0] += ((dentro ? 1 : 0) - c[0]) * paso; c[1] = ahora;
        float e = 1 + .035f * c[0], luz = b.active ? 1 : .55f;
        g.pose().pushPose();
        g.pose().translate(b.getX() + b.getWidth() / 2f, b.getY() + b.getHeight() / 2f, z);
        g.pose().scale(e, e, 1);
        g.pose().translate(-b.getWidth() / 2f, -b.getHeight() / 2f, 0);
        var p = Dibujo.pieza(nombre);
        g.setColor(luz, luz, luz, 1);
        for (int i = 0; i < 2; i++) {
            if (i == 1) { if (c[0] < .02f) break; brillo(g, c[0]); }
            if (punta > 0) Dibujo.tabla(g, p, -.5f, -.5f, b.getWidth() + 1, b.getHeight() + 1, punta);
            else Dibujo.imagen(g, p, -1, -1, b.getWidth() + 2, b.getHeight() + 2, false);
        }
        Dibujo.suma = false;
        g.setColor(1, 1, 1, 1);
        RenderSystem.defaultBlendFunc();
        if (punta > 0) {
            float ancho = letra().width(b.getMessage()), t = Math.min(1, (b.getWidth() - 15) / ancho);
            g.pose().translate(b.getWidth() / 2f, b.getHeight() / 2f, 1);
            g.pose().scale(t, t, 1);
            g.drawString(letra(), b.getMessage(), Math.round(-ancho / 2), -4, !b.active ? GRIS : dentro ? ORO : CREMA, true);
        }
        g.pose().popPose();
    }

    private static void brillo(GuiGraphics g, float cuanto) {
        g.setColor(1, .9f, .7f, .3f * cuanto);
        Dibujo.suma = true;
    }

    private Pantallas() {}
}
