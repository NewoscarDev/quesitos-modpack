"""Busca en Modrinth publicaciones oficiales de los mods que CurseForge no deja descargar automaticamente."""
import sys, re, json, urllib.request, urllib.parse
from concurrent.futures import ThreadPoolExecutor
def get(u):
    return json.load(urllib.request.urlopen(urllib.request.Request("https://api.modrinth.com/v2" + u, headers={"User-Agent": "modpack-identifier/1.0"}), timeout=30))
log = open(sys.argv[1], encoding="utf-8", errors="replace").read()
ex = sorted(set(re.findall(r"^(.+?): java\.lang\.Exception: This mod is excluded.*?\nPlease go to (\S+) and save this file to \S*?mods\\(.+?\.jar)", log, re.M)))
def look(e):
    name, url, f = e; out = [f"## {name} | {f}\n   {url}"]
    try:
        hits = get("/search?limit=4&query=" + urllib.parse.quote(re.sub(r"\(.*?\)", "", name)))["hits"]
        for h in hits:
            vs = get(f"/project/{h['project_id']}/version?" + urllib.parse.urlencode({"loaders": '["forge"]', "game_versions": '["1.20.1"]'}))
            out.append(f"   - {h['slug']} ({h['author']}, {h['title']}): " + (", ".join(v["files"][0]["filename"] for v in vs[:6]) or "nada para Forge 1.20.1"))
    except Exception as x: out.append("   error " + repr(x))
    return "\n".join(out)
print(len(ex), "mods excluidos")
with ThreadPoolExecutor(6) as p: print("\n".join(p.map(look, ex)))
