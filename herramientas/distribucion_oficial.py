"""Convierte la salida de Nebula en una distribution.json sin alojar mods ajenos.

- Mods: Modrinth o CurseForge, segun las fichas de packwiz.
- Forge y bibliotecas: maven.minecraftforge.net.
- Archivos derivados de Minecraft: se quitan; el launcher los genera en cada PC
  con el instalador oficial de Forge (seccion "quesitos" del servidor).
- Mods que su autor no deja descargar automaticamente: seccion "manualMods".
Uso: distribucion_oficial.py NEBULA_ROOT URL_BASE_PROPIA CARPETA_SALIDA"""
import sys, json, hashlib, pathlib, tomllib, shutil, urllib.request, urllib.parse
from concurrent.futures import ThreadPoolExecutor
raiz, base, salida = pathlib.Path(sys.argv[1]), sys.argv[2].rstrip("/") + "/", pathlib.Path(sys.argv[3])
aqui = pathlib.Path(__file__).resolve().parent.parent
MANUALES = {"obvious-bookshelves": {"page": "https://www.curseforge.com/minecraft/mc-mods/obvious-bookshelves/files/6210452"}}
h = lambda p, a: hashlib.new(a, p.read_bytes()).hexdigest()
fichas, manuales = {}, []
for f in (aqui / "pack/mods").glob("*.pw.toml"):
    t = tomllib.loads(f.read_text(encoding="utf-8")); t["slug"] = f.name.removesuffix(".pw.toml")
    d = t["download"]
    if t["slug"] in MANUALES:
        manuales.append({"name": t["name"], "file": t["filename"], d["hash-format"]: d["hash"], **MANUALES[t["slug"]]}); continue
    if "url" in d: url = d["url"]
    else:
        i = t["update"]["curseforge"]["file-id"]
        url = f"https://edge.forgecdn.net/files/{i // 1000}/{i % 1000}/{urllib.parse.quote(t['filename'])}"
    fichas[(d["hash-format"], d["hash"].lower())] = (t["name"], url)
dist = json.loads((raiz / "distribution.json").read_text(encoding="utf-8"))
srv = next(s for s in dist["servers"] if s["id"].startswith("Quesitos"))
jars = {h(p, "md5"): p for p in (raiz / "servers").rglob("forgemods/**/*.jar")}
forge = tomllib.loads((aqui / "pack/pack.toml").read_text(encoding="utf-8"))["versions"]
FV = f'{forge["minecraft"]}-{forge["forge"]}'
MAVEN = "https://maven.minecraftforge.net/"
generados, propios, usados = [], [], set()
def ruta(m):
    if m["artifact"].get("path"): return m["artifact"]["path"]
    i, _, ext = m["id"].partition("@"); g, a, v, *c = i.split(":")
    return f'{g.replace(".", "/")}/{a}/{v}/{a}-{v}{"-" + c[0] if c else ""}.{ext or "jar"}'
def forge_mod(m):
    if m["type"] == "VersionManifest":
        origen = next(p for p in raiz.rglob("*.json") if h(p, "md5") == m["artifact"]["MD5"])
        shutil.copy2(origen, salida / origen.name); m["artifact"]["url"] = base + origen.name; propios.append(origen.name); return True
    r = ruta(m)
    if r.startswith("net/minecraft/client/") or r.endswith(f"forge-{FV}-client.jar"):
        generados.append({"path": r, "MD5": m["artifact"]["MD5"]}); return False
    m["artifact"]["url"] = MAVEN + r
    return True
salida.mkdir(parents=True, exist_ok=True)
for m in srv["modules"]:
    if m["type"] == "ForgeHosted":
        m["artifact"]["url"] = MAVEN + ruta(m)
        m["subModules"] = [x for x in m["subModules"] if forge_mod(x)]
    elif m["type"] == "ForgeMod":
        p = jars[m["artifact"]["MD5"]]
        k = next((a, h(p, a)) for a in ("sha512", "sha1", "md5") if (a, h(p, a)) in fichas)
        m["name"], m["artifact"]["url"] = fichas[k]; usados.add(k)
    elif m["type"] == "File":
        m["artifact"]["url"] = base + "files/" + urllib.parse.quote(m["artifact"]["path"])
faltan = [v[0] for k, v in fichas.items() if k not in usados]
if faltan: sys.exit(f"Mods del pack ausentes en Nebula: {faltan}")
ins = f"net/minecraftforge/forge/{FV}/forge-{FV}-installer.jar"
b = urllib.request.urlopen(urllib.request.Request(MAVEN + ins, headers={"User-Agent": "modpack-builder/1.0"}), timeout=60).read()
srv["quesitos"] = {"forgeInstaller": {"url": MAVEN + ins, "size": len(b), "MD5": hashlib.md5(b).hexdigest()}, "generated": generados, "manualMods": manuales}
dist.pop("discord", None); dist["rss"] = ""; srv.pop("icon", None); srv["icon"] = base + "icono.png"; srv.pop("discord", None)
shutil.copy2(aqui / "arte/png/escudo-512.png", salida / "icono.png")
def todos(ms):
    for m in ms:
        yield m; yield from todos(m.get("subModules", []))
def prueba(m):
    u = m["artifact"]["url"]
    if u.startswith(base): return None
    try:
        r = urllib.request.urlopen(urllib.request.Request(u, method="HEAD", headers={"User-Agent": "modpack-builder/1.0"}), timeout=40)
        n = int(r.headers.get("Content-Length") or -1)
        return None if n in (-1, m["artifact"]["size"]) else f"TAMANO {u} {n}!={m['artifact']['size']}"
    except Exception as e: return f"{e} {u}"
ms = list(todos(srv["modules"]))
with ThreadPoolExecutor(12) as ex: errores = [e for e in ex.map(prueba, ms) if e]
(salida / "distribution.json").write_text(json.dumps(dist, indent=1, ensure_ascii=False), encoding="utf-8")
print(len(ms), "archivos;", sum(m["type"] == "ForgeMod" for m in ms), "mods;", len(generados), "generados en local;", len(manuales), "manual; propios:", propios)
print("ERRORES:" if errores else "Todos los enlaces oficiales responden con el tamano correcto.", *errores, sep="\n")
