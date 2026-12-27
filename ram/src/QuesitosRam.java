import java.awt.*;
import java.awt.event.*;
import java.awt.image.BufferedImage;
import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.nio.file.*;
import java.util.*;
import java.util.List;
import javax.imageio.ImageIO;
import javax.swing.*;
import javax.swing.plaf.basic.BasicSliderUI;

/**
 * Pregunta la memoria antes de abrir el juego. Prism lo ejecuta como "orden envoltorio" y le pasa la orden completa de Java.
 * Con "activar CARPETA PID" espera a que se cierre Prism y añade esa orden a una instalación que ya existía.
 */
public class QuesitosRam {
    static final String ENVOLTORIO = "\"\\\"$INST_JAVA\\\" -Xmx96m -jar \\\"$INST_MC_DIR/quesitos-ram.jar\\\"\"";
    static final int SEGUNDOS = 15;

    public static void main(String[] a) throws Exception {
        if (a.length == 3 && a[0].equals("activar")) { activar(Path.of(a[1]), Long.parseLong(a[2])); return; }
        if (a.length == 0) { System.err.println("Este programa lo abre Prism."); System.exit(1); }
        List<String> orden = new ArrayList<>(List.of(a));
        try {
            int gb = elegir(actual(orden));
            if (gb == 0) System.exit(0);   // ha cerrado la ventana: no quiere jugar
            poner(orden, gb);
            System.out.println("[Quesitos] Memoria elegida: " + gb + " GB");
        } catch (Throwable x) {
            orden = new ArrayList<>(List.of(a));   // si la ventana falla, el juego se abre como siempre
            System.out.println("[Quesitos] No se ha podido preguntar la memoria: " + x);
        }
        // Prism manda los datos de arranque por la entrada estándar: se hereda sin leerla.
        ProcessBuilder p = new ProcessBuilder(orden).inheritIO();
        p.environment().put("QUESITOS_RAM", "1");
        System.exit(p.start().waitFor());
    }

    // ---- Memoria ----
    static int actual(List<String> orden) {
        for (String s : orden) if (s.startsWith("-Xmx")) return (int) Math.round(megas(s.substring(4)) / 1024.0);
        return 0;
    }

    static long megas(String s) {
        long n = Long.parseLong(s.replaceAll("\\D", ""));
        return switch (Character.toLowerCase(s.charAt(s.length() - 1))) { case 'g' -> n * 1024; case 'm' -> n; case 'k' -> n / 1024; default -> n / 1048576; };
    }

    static void poner(List<String> orden, int gb) {
        int fin = Math.max(orden.indexOf("-cp"), 1);
        for (int i = fin - 1; i > 0; i--) {
            if (orden.get(i).startsWith("-Xmx")) orden.remove(i);
            else if (orden.get(i).startsWith("-Xms") && megas(orden.get(i).substring(4)) > gb * 1024L) orden.set(i, "-Xms" + gb + "g");
        }
        orden.add(1, "-Xmx" + gb * 1024 + "m");
    }

    static int total() {
        var so = (com.sun.management.OperatingSystemMXBean) java.lang.management.ManagementFactory.getOperatingSystemMXBean();
        return (int) Math.round(so.getTotalMemorySize() / 1073741824.0);
    }
    /** Deja siempre algo para Windows. */
    static int maximo(int total) { return Math.max(2, Math.min(32, total - (total > 12 ? 4 : 3))); }
    static int minimo(int total) { return Math.min(3, maximo(total)); }
    static int recomendada(int total) { return Math.min(maximo(total), total <= 8 ? 4 : total <= 12 ? 5 : total <= 16 ? 6 : 8); }

    static Path guardado() throws Exception {
        return Path.of(QuesitosRam.class.getProtectionDomain().getCodeSource().getLocation().toURI()).resolveSibling("config").resolve("quesitos-ram.txt");
    }
    static int leer() {
        try { return Integer.parseInt(Files.readString(guardado()).trim()); } catch (Exception x) { return 0; }
    }
    static void guardar(int gb) {
        try { Files.createDirectories(guardado().getParent()); Files.writeString(guardado(), gb + "\n"); } catch (Exception x) { System.out.println("[Quesitos] No se ha podido guardar la memoria: " + x); }
    }

    // ---- Ventana ----
    static int elegir(int actual) throws Exception {
        int total = total(), antes = leer(), min = minimo(total), max = maximo(total);
        int primera = Math.max(min, Math.min(max, antes > 0 ? antes : Math.max(actual, recomendada(total))));
        var respuesta = new java.util.concurrent.CompletableFuture<Integer>();
        SwingUtilities.invokeAndWait(() -> { try { new Ventana(total, min, max, primera, antes > 0, respuesta); } catch (Exception x) { respuesta.completeExceptionally(x); } });
        int gb = respuesta.get();
        if (gb > 0) guardar(gb);
        return gb;
    }

    static final Color CREMA = new Color(0xFFF6E0), ORO = new Color(0xFFD65A), OSCURO = new Color(0x1C0E07);

    static class Ventana extends JFrame {
        final BufferedImage fondo = imagen("fondo.jpg"), logo = imagen("logo.png"), tabla = imagen("boton.png"), tablaLuz = imagen("boton-luz.png");
        final Font letra = Font.createFont(Font.TRUETYPE_FONT, QuesitosRam.class.getResourceAsStream("/letra.ttf")), titulos = Font.createFont(Font.TRUETYPE_FONT, QuesitosRam.class.getResourceAsStream("/titulo.ttf"));
        final java.util.concurrent.CompletableFuture<Integer> respuesta;
        final JSlider barra;
        final JButton jugar;
        final int total;
        int quedan;
        javax.swing.Timer cuenta;

        static BufferedImage imagen(String n) throws IOException { return ImageIO.read(QuesitosRam.class.getResource("/" + n)); }

        Ventana(int total, int min, int max, int valor, boolean yaElegida, java.util.concurrent.CompletableFuture<Integer> respuesta) throws Exception {
            super("Quesitos");
            this.respuesta = respuesta; this.total = total;
            setIconImage(imagen("icono.png"));
            setDefaultCloseOperation(DO_NOTHING_ON_CLOSE);
            JPanel p = new JPanel(null) { @Override protected void paintComponent(Graphics g) { pintar((Graphics2D) g); } };
            p.setPreferredSize(new Dimension(720, 440));
            barra = new JSlider(min, max, valor);
            barra.setOpaque(false); barra.setSnapToTicks(true); barra.setMajorTickSpacing(1);
            barra.setUI(new Barra(barra)); barra.setBounds(90, 262, 540, 40);
            barra.getAccessibleContext().setAccessibleName("Memoria para el juego, en GB");
            jugar = new JButton() { @Override protected void paintComponent(Graphics g) { pintarBoton((Graphics2D) g, this); } };
            jugar.setBounds(230, 350, 260, 56); jugar.setBorder(null); jugar.setContentAreaFilled(false); jugar.setFocusPainted(false);
            jugar.setCursor(Cursor.getPredefinedCursor(Cursor.HAND_CURSOR));
            texto(0);
            p.add(barra); p.add(jugar);
            setContentPane(p); pack(); setResizable(false); setLocationRelativeTo(null);
            getRootPane().setDefaultButton(jugar);
            getRootPane().registerKeyboardAction(e -> fin(0), KeyStroke.getKeyStroke(KeyEvent.VK_ESCAPE, 0), JComponent.WHEN_IN_FOCUSED_WINDOW);
            addWindowListener(new WindowAdapter() { @Override public void windowClosing(WindowEvent e) { fin(0); } });
            jugar.addActionListener(e -> fin(barra.getValue()));
            barra.addChangeListener(e -> { parar(); repaint(); });
            barra.addMouseListener(new MouseAdapter() { @Override public void mousePressed(MouseEvent e) { parar(); } });
            if (yaElegida) {   // la primera vez espera lo que haga falta
                quedan = SEGUNDOS; texto(quedan);
                cuenta = new javax.swing.Timer(1000, e -> { if (--quedan <= 0) fin(barra.getValue()); else texto(quedan); });
                cuenta.start();
            }
            setAlwaysOnTop(true); setVisible(true); toFront(); barra.requestFocusInWindow(); setAlwaysOnTop(false);
        }

        void texto(int s) { jugar.setText(s > 0 ? "Jugar (" + s + ")" : "Jugar"); jugar.repaint(); }
        void parar() { if (cuenta != null) { cuenta.stop(); cuenta = null; texto(0); } }
        void fin(int gb) { if (cuenta != null) cuenta.stop(); dispose(); respuesta.complete(gb); }

        String consejo() {
            int v = barra.getValue(), r = recomendada(total);
            if (v < Math.min(r, 4)) return "Puede quedarse corta, mejor " + r + " GB.";
            if (v > total * 0.6) return "Cierra otros programas mientras juegas.";
            if (v == r) return "Es lo recomendado.";
            return "Recomendado: " + r + " GB.";
        }

        void pintar(Graphics2D g) {
            suave(g);
            g.drawImage(fondo, 0, 0, getContentPane().getWidth(), getContentPane().getHeight(), null);
            g.drawImage(logo, 172, 8, 376, 100, null);
            g.setColor(new Color(0xD81C0E07, true)); g.fillRoundRect(60, 116, 600, 218, 18, 18);
            g.setColor(new Color(0xD08A3C)); g.setStroke(new BasicStroke(2)); g.drawRoundRect(61, 117, 598, 216, 16, 16);
            centro(g, "¿Cuánta memoria le das al juego?", letra.deriveFont(22f), CREMA, 152);
            centro(g, barra.getValue() + " GB", titulos.deriveFont(62f), ORO, 226);
            g.setFont(letra.deriveFont(15f)); g.setColor(CREMA);
            g.drawString(barra.getMinimum() + " GB", 92, 258);
            String m = barra.getMaximum() + " GB"; g.drawString(m, 628 - g.getFontMetrics().stringWidth(m), 258);
            centro(g, "Tu PC tiene " + total + " GB. " + consejo(), letra.deriveFont(16f), CREMA, 321);
        }

        void pintarBoton(Graphics2D g, JButton b) {
            suave(g);
            boolean luz = b.getModel().isRollover() || b.isFocusOwner();
            g.drawImage(luz ? tablaLuz : tabla, 0, 0, b.getWidth(), b.getHeight(), null);
            Font f = letra.deriveFont(Font.BOLD, 23f); g.setFont(f);
            var m = g.getFontMetrics(); int x = (b.getWidth() - m.stringWidth(b.getText())) / 2, y = (b.getHeight() - m.getHeight()) / 2 + m.getAscent();
            g.setColor(OSCURO); g.drawString(b.getText(), x, y);
        }

        static void centro(Graphics2D g, String s, Font f, Color c, int y) {
            g.setFont(f); int x = (720 - g.getFontMetrics().stringWidth(s)) / 2;
            g.setColor(OSCURO); g.drawString(s, x + 1, y + 2); g.setColor(c); g.drawString(s, x, y);
        }
        static void suave(Graphics2D g) {
            g.setRenderingHint(RenderingHints.KEY_ANTIALIASING, RenderingHints.VALUE_ANTIALIAS_ON);
            g.setRenderingHint(RenderingHints.KEY_TEXT_ANTIALIASING, RenderingHints.VALUE_TEXT_ANTIALIAS_ON);
            g.setRenderingHint(RenderingHints.KEY_INTERPOLATION, RenderingHints.VALUE_INTERPOLATION_BICUBIC);
        }
    }

    /** Barra propia sobre la de Java: conserva el teclado, el ratón y los lectores de pantalla. */
    static class Barra extends BasicSliderUI {
        Barra(JSlider s) { super(s); }
        @Override protected Dimension getThumbSize() { return new Dimension(30, 34); }
        @Override public void paintFocus(Graphics g) {}
        @Override public void paintTicks(Graphics g) {}
        @Override public void paintTrack(Graphics g0) {
            Graphics2D g = (Graphics2D) g0; Ventana.suave(g);
            int y = trackRect.y + trackRect.height / 2 - 6, x = trackRect.x, w = trackRect.width, c = thumbRect.x + thumbRect.width / 2;
            g.setColor(OSCURO); g.fillRoundRect(x - 2, y - 2, w + 4, 16, 14, 14);
            g.setColor(new Color(0x5A3A22)); g.fillRoundRect(x, y, w, 12, 10, 10);
            g.setPaint(new GradientPaint(0, y, new Color(0xFFDD6B), 0, y + 12, new Color(0xD08A1E))); g.fillRoundRect(x, y, c - x, 12, 10, 10);
        }
        @Override public void paintThumb(Graphics g0) {
            Graphics2D g = (Graphics2D) g0; Ventana.suave(g);
            int d = 28, x = thumbRect.x + (thumbRect.width - d) / 2, y = thumbRect.y + (thumbRect.height - d) / 2;
            g.setColor(OSCURO); g.fillOval(x - 1, y - 1, d + 2, d + 2);
            g.setPaint(new GradientPaint(0, y, new Color(0xFFE27A), 0, y + d, new Color(0xE0991F))); g.fillOval(x + 1, y + 1, d - 2, d - 2);
            g.setColor(new Color(0xB87412)); g.fillOval(x + 7, y + 7, 7, 7); g.fillOval(x + 16, y + 13, 6, 6); g.fillOval(x + 9, y + 17, 5, 5);
            if (slider.isFocusOwner()) { g.setColor(CREMA); g.setStroke(new BasicStroke(2)); g.drawOval(x, y, d - 1, d - 1); }
        }
        /** Un clic en la barra lleva el queso hasta ahí, no un paso. */
        @Override protected TrackListener createTrackListener(JSlider s) {
            return new TrackListener() {
                @Override public void mousePressed(MouseEvent e) { if (!thumbRect.contains(e.getPoint())) slider.setValue(valueForXPosition(e.getX())); super.mousePressed(e); }
                @Override public boolean shouldScroll(int d) { return false; }
            };
        }
    }

    // ---- Instalaciones que ya existían ----
    static void activar(Path instancia, long prism) throws Exception {
        var p = ProcessHandle.of(prism);
        if (p.isPresent()) p.get().onExit().get();   // Prism reescribe su configuración mientras está abierto
        Path f = instancia.resolve("instance.cfg");
        String antes = Files.readString(f, StandardCharsets.UTF_8), nuevo = conVentana(antes);
        if (nuevo == null) return;
        Files.copy(f, instancia.resolve("instance.cfg.antes-de-ram"), StandardCopyOption.REPLACE_EXISTING);
        Path t = instancia.resolve("instance.cfg.nuevo");
        Files.writeString(t, nuevo, StandardCharsets.UTF_8);
        Files.move(t, f, StandardCopyOption.REPLACE_EXISTING);
    }

    /** La configuración con la ventana puesta, o null si ya la tiene o el jugador usa una orden suya. */
    static String conVentana(String cfg) {
        String fin = cfg.contains("\r\n") ? "\r\n" : "\n";
        List<String> l = new ArrayList<>(List.of(cfg.split("\r?\n", -1)));
        for (String s : l) if (s.startsWith("WrapperCommand=") && !s.substring(15).isBlank() && !s.equals("WrapperCommand=\"\"")) return null;
        int general = l.indexOf("[General]");
        if (general < 0) return null;
        l.removeIf(s -> s.startsWith("WrapperCommand=") || s.startsWith("OverrideCommands="));
        l.addAll(general + 1, List.of("OverrideCommands=true", "WrapperCommand=" + ENVOLTORIO));
        return String.join(fin, l);
    }
}
