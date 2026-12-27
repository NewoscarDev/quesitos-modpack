package quesitos.tab;

import com.mojang.blaze3d.systems.RenderSystem;
import com.mojang.blaze3d.vertex.PoseStack;
import java.util.ArrayList;
import java.util.Comparator;
import java.util.List;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.Font;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.gui.components.PlayerFaceRenderer;
import net.minecraft.client.multiplayer.ClientPacketListener;
import net.minecraft.client.multiplayer.PlayerInfo;
import net.minecraft.client.multiplayer.ServerData;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceLocation;
import net.minecraftforge.api.distmarker.Dist;
import net.minecraftforge.client.event.RenderGuiOverlayEvent;
import net.minecraftforge.client.gui.overlay.VanillaGuiOverlay;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.common.Mod;

// Se compila contra nombres SRG (los que Forge usa en el juego); el nombre oficial va en cada comentario.
@Mod.EventBusSubscriber(modid = "quesitostab", value = Dist.CLIENT)
public final class TabRenderer {
    private static final ResourceLocation FRAME = new ResourceLocation("quesitostab", "textures/gui/frame.png");
    // Medidas en pixeles de la textura
    private static final int TW = 734, TH = 574, SHEET = 1024;
    private static final int ROWS = 9, ROW_X = 69, ROW_Y = 156, ROW_W = 599, ROW_H = 31, PITCH = 35, GAP = 6, MAX_COLS = 4;
    private static final int GREEN = 0xFF2BE52B, WHITE = 0xFFFFFFFF;

    private TabRenderer() {
    }

    @SubscribeEvent
    public static void onOverlay(RenderGuiOverlayEvent.Pre event) {
        if (!event.getOverlay().id().equals(VanillaGuiOverlay.PLAYER_LIST.id())) return;
        Minecraft mc = Minecraft.m_91087_();                                  // getInstance
        ClientPacketListener net = mc.m_91403_();                             // getConnection
        if (net == null || mc.f_91074_ == null || !mc.f_91066_.f_92099_.m_90857_()) return; // player, options.keyPlayerList.isDown
        List<PlayerInfo> players = new ArrayList<>(net.m_246170_());          // getListedOnlinePlayers
        if (mc.m_91090_() && players.size() <= 1) return;                     // isLocalServer: como el TAB normal
        event.setCanceled(true);
        players.sort(Comparator.comparing(p -> p.m_105312_().getName(), String.CASE_INSENSITIVE_ORDER));
        draw(event.getGuiGraphics(), mc, net, players);
    }

    private static void draw(GuiGraphics g, Minecraft mc, ClientPacketListener net, List<PlayerInfo> players) {
        int sw = g.m_280182_(), sh = g.m_280206_();                           // guiWidth, guiHeight
        float k = Math.min(sh * 0.66f / TH, sw * 0.9f / TW);
        PoseStack pose = g.m_280168_();                                       // pose
        pose.m_85836_();                                                      // pushPose
        pose.m_252880_((sw - TW * k) / 2f, Math.max(4f, sh * 0.06f), 300f);   // translate: por delante del chat
        pose.m_85841_(k, k, 1f);                                              // scale
        Font font = mc.f_91062_;

        g.m_280509_(42, 150, 692, 484, 0xCC1A1316);                           // fill: fondo
        int cols = Math.min(MAX_COLS, Math.max(1, (players.size() + ROWS - 1) / ROWS));
        int colW = (ROW_W - GAP * (cols - 1)) / cols;
        int shown = Math.min(players.size(), cols * ROWS);
        for (int i = 0; i < cols * ROWS; i++) {
            int x = ROW_X + (i / ROWS) * (colW + GAP), y = ROW_Y + (i % ROWS) * PITCH;
            g.m_280509_(x, y, x + colW, y + ROW_H, 0x26FFFFFF);
            if (i < shown) row(g, mc, font, players.get(i), x, y, colW);
        }

        RenderSystem.enableBlend();
        RenderSystem.defaultBlendFunc();
        g.m_280411_(FRAME, 0, 0, TW, TH, 0f, 0f, TW, TH, SHEET, SHEET);       // blit
        RenderSystem.disableBlend();

        ServerData sd = mc.m_91089_();                                        // getCurrentServer
        String max = sd != null && sd.f_263840_ != null ? "/" + sd.f_263840_.f_271503_() : ""; // players.max
        PlayerInfo me = net.m_104949_(mc.f_91074_.m_20148_());                // getPlayerInfo(getUUID)
        int ping = me == null ? 0 : me.m_105330_();                           // getLatency
        text(g, font, Component.m_237113_("Jugadores: " + players.size() + max), 110, 514, 2f, 186, WHITE);
        float x = text(g, font, Component.m_237113_("Ping: "), 358, 514, 2f, 70, WHITE);
        text(g, font, Component.m_237113_(ping + "ms"), 358 + x, 514, 2f, 496 - 358 - x, color(ping));
        x = text(g, font, Component.m_237113_("Tú: "), 556, 514, 2f, 60, WHITE);
        text(g, font, Component.m_237113_("online"), 556 + x, 514, 2f, 672 - 556 - x, GREEN);
        pose.m_85849_();                                                      // popPose
    }

    private static void row(GuiGraphics g, Minecraft mc, Font font, PlayerInfo p, int x, int y, int w) {
        PlayerFaceRenderer.m_280354_(g, p.m_105337_(), x + 4, y, 32);         // cara del jugador
        int name = w > 400 ? 64 : 42;
        text(g, font, mc.f_91065_.m_93088_().m_94549_(p), x + name, y + ROW_H / 2f, 2.7f, w - name - 46, WHITE); // gui.getTabList().getNameForDisplay
        int ms = p.m_105330_(), c = color(ms);
        int bars = ms < 150 ? 5 : ms < 300 ? 4 : ms < 600 ? 3 : ms < 1000 ? 2 : 1;
        for (int b = 0; b < 5; b++) {
            int bx = x + w - 38 + b * 7, h = 8 + b * 4;
            g.m_280509_(bx, y + 28 - h, bx + 5, y + 28, b < bars ? c : 0x66000000);
        }
    }

    private static int color(int ms) {
        return ms < 150 ? GREEN : ms < 300 ? 0xFFFFD84A : 0xFFFF5A4A;
    }

    /** Texto centrado en vertical; se encoge si no cabe. Devuelve el ancho ocupado. */
    private static float text(GuiGraphics g, Font font, Component t, float x, float cy, float scale, float maxW, int color) {
        int w = Math.max(1, font.m_92852_(t));                                // width
        float s = Math.min(scale, maxW / w);
        PoseStack pose = g.m_280168_();
        pose.m_85836_();
        pose.m_252880_(x, cy - 4f * s, 0f);
        pose.m_85841_(s, s, 1f);
        g.m_280614_(font, t, 0, 0, color, true);                              // drawString
        pose.m_85849_();
        return w * s;
    }
}
