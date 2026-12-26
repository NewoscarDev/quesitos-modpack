using System;
using System.Collections.Generic;
using System.Diagnostics;
using System.Drawing;
using System.Drawing.Drawing2D;
using System.Drawing.Text;
using System.IO;
using System.Net;
using System.Runtime.InteropServices;
using System.Threading;
using System.Windows.Forms;

class Ventana : Form
{
    static readonly string[] Frases = { "Despertando al dragón...", "Afilando hachas...", "Curando el queso...", "Encendiendo antorchas...", "Botando el drakkar...", "Escondiendo el gruyer..." };
    static readonly Color Crema = Color.FromArgb(246, 236, 216), Queso = Color.FromArgb(246, 196, 69);

    enum Modo { Bienvenida, Trabajando, FaltaMod, Error }
    Modo modo; string titulo = "", texto = "", boton = ""; int porcentaje;
    ModManual mod;

    readonly PrivateFontCollection fuentes = new PrivateFontCollection();
    readonly Font fTitulo, fTexto, fBoton;
    readonly Image logo = Imagen("logo.png"), tablon = Imagen("tablon-queso.png"), tablonLuz = Imagen("tablon-queso-luz.png");
    readonly System.Windows.Forms.Timer reloj = new System.Windows.Forms.Timer();
    float esc = 1; int tic; bool sobreBoton, sobreCerrar;
    static readonly RectangleF RBoton = new RectangleF(170, 338, 360, 71), RCerrar = new RectangleF(658, 0, 42, 34);

    static Image Imagen(string n) { return Image.FromStream(Instalacion.Recurso(n)); }

    Ventana()
    {
        byte[] ttf; using (var m = new MemoryStream()) { Instalacion.Recurso("Metamorphous.ttf").CopyTo(m); ttf = m.ToArray(); }
        IntPtr p = Marshal.AllocCoTaskMem(ttf.Length); Marshal.Copy(ttf, 0, p, ttf.Length); fuentes.AddMemoryFont(p, ttf.Length); // GDI+ exige que esa memoria siga viva
        fTitulo = new Font(fuentes.Families[0], 21, GraphicsUnit.Pixel); fBoton = new Font(fuentes.Families[0], 22, GraphicsUnit.Pixel);
        fTexto = new Font("Segoe UI", 16, GraphicsUnit.Pixel);
        Text = "Quesitos"; FormBorderStyle = FormBorderStyle.None; StartPosition = FormStartPosition.CenterScreen; DoubleBuffered = true; KeyPreview = true;
        Icon = new Icon(Instalacion.Recurso("quesitos.ico"));
        using (var g = CreateGraphics()) esc = g.DpiX / 96f;
        ClientSize = new Size((int)(700 * esc), (int)(440 * esc));
        reloj.Interval = 50; reloj.Tick += delegate { tic++; if (modo == Modo.Trabajando) Invalidate(); }; reloj.Start();

        if (Instalacion.Instalado) Empezar();
        else Poner(Modo.Bienvenida, "El dragón guarda nuestro queso", "Aquí se instala todo lo necesario para entrar al servidor.\nNecesitas tu cuenta de Minecraft Java y unos 3 GB libres.", "Instalar");
    }

    void Poner(Modo m, string ti, string te, string b) { modo = m; titulo = ti; texto = te; boton = b; AccessibleName = ti + " " + te; Invalidate(); }
    void Desde(Action a) { if (IsHandleCreated && !IsDisposed) BeginInvoke(a); }

    void Empezar()
    {
        Poner(Modo.Trabajando, "", "Un momento...", ""); porcentaje = 0;
        var h = new Thread(Trabajar); h.IsBackground = true; h.SetApartmentState(ApartmentState.STA); h.Start();
    }

    void Estado(string t, int p) { Desde(delegate { texto = t; porcentaje = p; Invalidate(); }); }

    void Trabajar()
    {
        try
        {
            while (!IsHandleCreated) Thread.Sleep(20);
            Instalacion.CopiarPrograma();
            Estado("Descargando el lanzador...", 0);
            Instalacion.InstalarPrism(p => Estado("Descargando el lanzador...", p * 8 / 10));
            Estado("Preparando el modpack...", 85);
            Instalacion.PrepararInstancia();
            foreach (var m in Instalacion.ManualesPendientes())
            {
                if (Instalacion.RecogerDeDescargas(m)) continue;
                var actual = m;
                Desde(delegate { mod = actual; Poner(Modo.FaltaMod, "Falta un trozo de queso", "El autor de " + actual.nombre + " pide descargarlo desde su página.\nPulsa el botón, descárgalo y vuelve: lo recogeremos de Descargas.\nSolo hay que hacerlo una vez.", "Abrir la página"); });
                while (!Instalacion.RecogerDeDescargas(m)) Thread.Sleep(1500);
                Desde(delegate { Poner(Modo.Trabajando, "", "¡Lo tenemos!", ""); });
            }
            Estado("Abriendo el juego...", 100);
            var prism = Instalacion.Jugar();
            // Se cierra cuando Prism ya enseña algo, para no dejar un hueco sin nada en pantalla.
            for (int i = 0; i < 40; i++) { Thread.Sleep(250); prism.Refresh(); if (prism.HasExited || prism.MainWindowHandle != IntPtr.Zero) break; }
            Desde(Close);
        }
        catch (Exception e)
        {
            string detalle = e is WebException ? "No hay conexión o la descarga ha fallado.\nComprueba internet y vuelve a intentarlo." : e.Message;
            try { File.WriteAllText(Path.Combine(Instalacion.Carpeta, "error.txt"), e.ToString()); } catch (Exception) { }
            Desde(delegate { Poner(Modo.Error, "El dragón ha tropezado", detalle, "Reintentar"); });
        }
    }

    void Pulsar()
    {
        if (modo == Modo.Bienvenida || modo == Modo.Error) Empezar();
        else if (modo == Modo.FaltaMod && mod.pagina.StartsWith("https://")) Process.Start(mod.pagina);
    }

    protected override void OnPaint(PaintEventArgs e)
    {
        var g = e.Graphics; g.ScaleTransform(esc, esc);
        g.SmoothingMode = SmoothingMode.AntiAlias; g.InterpolationMode = InterpolationMode.HighQualityBicubic; g.TextRenderingHint = TextRenderingHint.AntiAliasGridFit;
        var todo = new RectangleF(0, 0, 700, 440);
        using (var b = new LinearGradientBrush(todo, Color.FromArgb(8, 17, 32), Color.FromArgb(30, 48, 74), 90f)) g.FillRectangle(b, todo);
        using (var c = new GraphicsPath()) { c.AddEllipse(60, 300, 580, 300); using (var b = new PathGradientBrush(c)) { b.CenterColor = Color.FromArgb(70, 255, 154, 61); b.SurroundColors = new[] { Color.Transparent }; g.FillPath(b, c); } }
        using (var p = new Pen(Color.FromArgb(74, 85, 97), 3)) g.DrawRectangle(p, 1.5f, 1.5f, 697, 437);

        g.DrawImage(logo, 115, 40, 470, 125);
        using (var b = new SolidBrush(sobreCerrar ? Color.White : Color.FromArgb(150, 170, 190))) Centrado(g, "×", fTitulo, b, RCerrar);

        using (var crema = new SolidBrush(Crema)) using (var suave = new SolidBrush(Color.FromArgb(211, 219, 228)))
        {
            if (modo == Modo.Trabajando)
            {
                Rueda(g, 350, 262, 56);
                Centrado(g, Frases[tic / 70 % Frases.Length], fTitulo, crema, new RectangleF(20, 332, 660, 34));
                Centrado(g, texto, fTexto, suave, new RectangleF(20, 368, 660, 28));
                return;
            }
            Centrado(g, titulo, fTitulo, crema, new RectangleF(20, 194, 660, 36));
            Centrado(g, texto, fTexto, suave, new RectangleF(40, 234, 620, 92));
            g.DrawImage(sobreBoton ? tablonLuz : tablon, RBoton);
            using (var b = new SolidBrush(Color.FromArgb(42, 22, 6))) Centrado(g, boton, fBoton, b, RBoton);
        }
    }

    static void Centrado(Graphics g, string s, Font f, Brush b, RectangleF r)
    {
        using (var c = new StringFormat { Alignment = StringAlignment.Center, LineAlignment = StringAlignment.Center }) g.DrawString(s, f, b, r, c);
    }

    void Rueda(Graphics g, float x, float y, float r)
    {
        var caja = new RectangleF(x - r, y - r, 2 * r, 2 * r); float llenas = porcentaje / 12.5f;
        using (var b = new SolidBrush(Color.FromArgb(43, 26, 16))) g.FillEllipse(b, caja);
        for (int i = 0; i < 8; i++)
        {
            // La cuña en curso late para que se note que no está parado.
            double a = i < (int)llenas ? 1 : i == (int)llenas ? .3 + .3 * Math.Sin(tic / 5.0) : 0;
            if (a > 0) using (var b = new SolidBrush(Color.FromArgb((int)(255 * a), Queso))) g.FillPie(b, caja.X, caja.Y, caja.Width, caja.Height, -90 + 45 * i + 1.5f, 42);
        }
        using (var p = new Pen(Color.FromArgb(93, 104, 116), 7)) g.DrawEllipse(p, caja);
        using (var b = new SolidBrush(Color.FromArgb(126, 138, 151))) g.FillEllipse(b, x - 12, y - 12, 24, 24);
    }

    bool HayBoton { get { return modo != Modo.Trabajando; } }
    protected override void OnMouseMove(MouseEventArgs e)
    {
        var p = new PointF(e.X / esc, e.Y / esc); bool b = HayBoton && RBoton.Contains(p), c = RCerrar.Contains(p);
        if (b != sobreBoton || c != sobreCerrar) { sobreBoton = b; sobreCerrar = c; Cursor = b || c ? Cursors.Hand : Cursors.Default; Invalidate(); }
    }
    protected override void OnMouseDown(MouseEventArgs e)
    {
        if (e.Button != MouseButtons.Left) return;
        var p = new PointF(e.X / esc, e.Y / esc);
        if (RCerrar.Contains(p)) Close();
        else if (HayBoton && RBoton.Contains(p)) Pulsar();
        else { ReleaseCapture(); SendMessage(Handle, 0xA1, (IntPtr)2, IntPtr.Zero); } // Arrastrar la ventana
    }
    protected override void OnKeyDown(KeyEventArgs e) { if (e.KeyCode == Keys.Enter && HayBoton) Pulsar(); else if (e.KeyCode == Keys.Escape) Close(); }
    [DllImport("user32.dll")] static extern bool ReleaseCapture();
    [DllImport("user32.dll")] static extern IntPtr SendMessage(IntPtr h, int m, IntPtr w, IntPtr l);

    [STAThread]
    static void Main()
    {
        bool primero;
        using (new Mutex(true, "QuesitosLanzador", out primero))
        {
            if (!primero) return;
            ServicePointManager.SecurityProtocol = SecurityProtocolType.Tls12;
            Application.EnableVisualStyles();
            Application.Run(new Ventana());
        }
    }
}
