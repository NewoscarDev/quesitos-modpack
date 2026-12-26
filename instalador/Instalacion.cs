using System;
using System.Collections.Generic;
using System.Diagnostics;
using System.IO;
using System.IO.Compression;
using System.Net;
using System.Reflection;
using System.Runtime.InteropServices;
using System.Security.Cryptography;
using System.Text;
using System.Web.Script.Serialization;

#pragma warning disable 649 // Los rellena el lector de JSON.
class ModManual { public string nombre; public string archivo; public string sha1; public string pagina; }
#pragma warning restore 649

/// <summary>Todo lo que toca el disco o la red. No sabe nada de ventanas.</summary>
class Instalacion
{
    const string PrismUrl = "https://github.com/PrismLauncher/PrismLauncher/releases/download/12.0.0/PrismLauncher-Windows-MinGW-w64-Portable-12.0.0.zip";
    const string PrismSha256 = "5bbcca31731ec5e267e8492899f51f983b4ee2ba79e220d1ba467c651073e593";
    const string Minecraft = "1.20.1", Forge = "47.4.32";

    // Las variables de entorno solo sirven para probar sin tocar la instalación real.
    public static string Web { get { return Entorno("QUESITOS_URL", "https://newoscardev.github.io/quesitos-modpack/"); } }
    public static string Carpeta { get { return Entorno("QUESITOS_DIR", Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.LocalApplicationData), "Quesitos")); } }
    static string Entorno(string n, string d) { var v = Environment.GetEnvironmentVariable(n); return string.IsNullOrEmpty(v) ? d : v; }

    public static string Programa { get { return Path.Combine(Carpeta, "Quesitos.exe"); } }
    static string Prism { get { return Path.Combine(Carpeta, "prism"); } }
    static string PrismExe { get { return Path.Combine(Prism, "prismlauncher.exe"); } }
    static string Instancia { get { return Path.Combine(Prism, "instances", "Quesitos"); } }
    static string Minecraft_ { get { return Path.Combine(Instancia, ".minecraft"); } }

    public static bool Instalado { get { return File.Exists(PrismExe) && File.Exists(Path.Combine(Instancia, "instance.cfg")); } }

    /// <summary>Copia este programa a su carpeta y crea los accesos directos.</summary>
    public static void CopiarPrograma()
    {
        string yo = Assembly.GetExecutingAssembly().Location;
        if (string.Equals(Path.GetFullPath(yo), Path.GetFullPath(Programa), StringComparison.OrdinalIgnoreCase)) return;
        bool primera = !File.Exists(Programa);
        Directory.CreateDirectory(Carpeta);
        File.WriteAllBytes(Programa, File.ReadAllBytes(yo));
        SHChangeNotify(0x08000000, 0, IntPtr.Zero, IntPtr.Zero); // Windows guarda los iconos; así enseña el nuevo.
        if (!primera || Environment.GetEnvironmentVariable("QUESITOS_DIR") != null) return;
        AccesoDirecto(Environment.GetFolderPath(Environment.SpecialFolder.DesktopDirectory));
        AccesoDirecto(Environment.GetFolderPath(Environment.SpecialFolder.Programs));
    }

    static void AccesoDirecto(string carpeta)
    {
        dynamic shell = Activator.CreateInstance(Type.GetTypeFromProgID("WScript.Shell"));
        dynamic l = shell.CreateShortcut(Path.Combine(carpeta, "Quesitos.lnk"));
        l.TargetPath = Programa; l.WorkingDirectory = Carpeta; l.Description = "Entrar al servidor Quesitos"; l.Save();
    }

    public static void InstalarPrism(Action<int> progreso)
    {
        if (File.Exists(PrismExe)) return;
        Directory.CreateDirectory(Carpeta);
        string zip = Path.Combine(Carpeta, "prism.zip"), temporal = Path.Combine(Carpeta, "prism.nuevo");
        Descargar(PrismUrl, zip, progreso);
        if (Hash(zip, SHA256.Create()) != PrismSha256) { File.Delete(zip); throw new Exception("Prism se ha descargado mal. Vuelve a intentarlo."); }
        if (Directory.Exists(temporal)) Directory.Delete(temporal, true);
        ZipFile.ExtractToDirectory(zip, temporal);
        if (Directory.Exists(Prism)) throw new Exception("La carpeta " + Prism + " está a medias. Cámbiale el nombre y vuelve a intentarlo.");
        Directory.Move(temporal, Prism);
        File.Delete(zip);
    }

    public static void PrepararInstancia()
    {
        string cfgPrism = Path.Combine(Prism, "prismlauncher.cfg");
        if (!File.Exists(cfgPrism)) Escribir(cfgPrism,
            "[General]\nConfigVersion=1.3\nLanguage=es\nApplicationTheme=dark\nIconTheme=flat_white\n" +
            "AutomaticJavaDownload=true\nAutomaticJavaSwitch=true\nUserAskedAboutAutomaticJavaDownload=true\nSelectedInstance=Quesitos\n");

        Directory.CreateDirectory(Minecraft_);
        string cfg = Path.Combine(Instancia, "instance.cfg");
        string orden = "PreLaunchCommand=\"\\\"$INST_JAVA\\\" -jar packwiz-installer-bootstrap.jar " + Web + "pack/pack.toml\"";
        if (!File.Exists(cfg)) Escribir(cfg,
            "[General]\nConfigVersion=1.3\nInstanceType=OneSix\nname=Quesitos\niconKey=quesitos\nOverrideCommands=true\n" + orden + "\n" +
            "OverrideMemory=true\nMinMemAlloc=1024\nMaxMemAlloc=" + MemoriaMb() + "\n" +
            "JoinServerOnLaunch=false\n");
        else
        {
            // La versión 0.1.0 entraba sola al servidor; ahora se entra desde el menú.
            string antes = File.ReadAllText(cfg), ahora = antes.Replace("JoinServerOnLaunch=true", "JoinServerOnLaunch=false");
            if (ahora != antes) Escribir(cfg, ahora);
        }

        string mmc = Path.Combine(Instancia, "mmc-pack.json");
        if (!File.Exists(mmc)) Escribir(mmc,
            "{\"formatVersion\":1,\"components\":[{\"uid\":\"net.minecraft\",\"version\":\"" + Minecraft + "\",\"important\":true}," +
            "{\"uid\":\"net.minecraftforge\",\"version\":\"" + Forge + "\"}]}");

        Extraer("packwiz-installer-bootstrap.jar", Path.Combine(Minecraft_, "packwiz-installer-bootstrap.jar"));
        string icono = Path.Combine(Prism, "icons", "quesitos.png");
        if (File.Exists(icono)) File.Delete(icono); // Puede ser el de una versión anterior.
        Extraer("icono.png", icono);
    }

    /// <summary>6 GB, o la mitad de la memoria del ordenador si tiene poca.</summary>
    static int MemoriaMb()
    {
        var m = new MEMORYSTATUSEX(); m.dwLength = (uint)Marshal.SizeOf(typeof(MEMORYSTATUSEX));
        if (!GlobalMemoryStatusEx(ref m)) return 6144;
        int mitad = (int)(m.ullTotalPhys / 1048576 / 2);
        return Math.Max(3584, Math.Min(6144, mitad / 256 * 256));
    }

    public static List<ModManual> ManualesPendientes()
    {
        string texto;
        try { using (var w = new WebClient()) { w.Encoding = Encoding.UTF8; texto = w.DownloadString(Web + "manuales.json"); } }
        catch (WebException) { return new List<ModManual>(); } // Sin conexión: Prism dará su propio aviso.
        var todos = new JavaScriptSerializer().Deserialize<List<ModManual>>(texto);
        todos.RemoveAll(m => HashIgual(Destino(m), m.sha1));
        return todos;
    }

    // GetFileName impide que la lista escriba fuera de la carpeta de mods.
    static string Destino(ModManual m) { return Path.Combine(Minecraft_, "mods", Path.GetFileName(m.archivo)); }

    /// <summary>Busca el mod en Descargas por su huella, aunque el navegador le cambiara el nombre.</summary>
    public static bool RecogerDeDescargas(ModManual m)
    {
        string prefijo = m.archivo.Split('-', '.')[0], descargas = Descargas();
        if (!Directory.Exists(descargas)) return false;
        foreach (string f in Directory.GetFiles(descargas, prefijo + "*.jar"))
            if (HashIgual(f, m.sha1))
            {
                Directory.CreateDirectory(Path.GetDirectoryName(Destino(m)));
                File.Copy(f, Destino(m), true);
                return true;
            }
        return false;
    }

    public static Process Jugar()
    {
        return Process.Start(new ProcessStartInfo(PrismExe, "--launch Quesitos") { WorkingDirectory = Prism, UseShellExecute = false });
    }

    static string Descargas()
    {
        string v = Environment.GetEnvironmentVariable("QUESITOS_DESCARGAS"); if (!string.IsNullOrEmpty(v)) return v;
        IntPtr p;
        if (SHGetKnownFolderPath(new Guid("374DE290-123F-4565-9164-39C4925E467B"), 0, IntPtr.Zero, out p) == 0)
            try { return Marshal.PtrToStringUni(p); } finally { Marshal.FreeCoTaskMem(p); }
        return Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.UserProfile), "Downloads");
    }

    static void Descargar(string url, string destino, Action<int> progreso)
    {
        var r = (HttpWebRequest)WebRequest.Create(url); r.UserAgent = "Quesitos"; r.Timeout = 30000; r.ReadWriteTimeout = 30000;
        using (var resp = r.GetResponse()) using (var s = resp.GetResponseStream()) using (var f = File.Create(destino))
        {
            var b = new byte[81920]; long hecho = 0; int n;
            while ((n = s.Read(b, 0, b.Length)) > 0) { f.Write(b, 0, n); hecho += n; if (resp.ContentLength > 0) progreso((int)(hecho * 100 / resp.ContentLength)); }
        }
    }

    static bool HashIgual(string f, string sha1)
    {
        try { return File.Exists(f) && Hash(f, SHA1.Create()) == sha1.ToLowerInvariant(); }
        catch (IOException) { return false; } // El navegador aún lo está escribiendo.
    }
    static string Hash(string f, HashAlgorithm h) { using (h) using (var s = File.OpenRead(f)) return BitConverter.ToString(h.ComputeHash(s)).Replace("-", "").ToLowerInvariant(); }
    static void Escribir(string f, string t) { File.WriteAllText(f, t, new UTF8Encoding(false)); }
    static void Extraer(string recurso, string destino)
    {
        if (File.Exists(destino)) return;
        Directory.CreateDirectory(Path.GetDirectoryName(destino));
        using (var s = Recurso(recurso)) using (var f = File.Create(destino)) s.CopyTo(f);
    }
    public static Stream Recurso(string n) { return Assembly.GetExecutingAssembly().GetManifestResourceStream(n); }

    [StructLayout(LayoutKind.Sequential)]
    struct MEMORYSTATUSEX { public uint dwLength, dwMemoryLoad; public ulong ullTotalPhys, a, b, c, d, e, f; }
    [DllImport("kernel32.dll")] static extern bool GlobalMemoryStatusEx(ref MEMORYSTATUSEX m);
    [DllImport("shell32.dll")] static extern void SHChangeNotify(int evento, uint tipo, IntPtr a, IntPtr b);
    [DllImport("shell32.dll")] static extern int SHGetKnownFolderPath([MarshalAs(UnmanagedType.LPStruct)] Guid id, uint flags, IntPtr token, out IntPtr path);
}
