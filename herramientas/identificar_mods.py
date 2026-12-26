"""Identifica los .jar por hash en Modrinth. Solo LEE la carpeta de mods."""
import sys, json, hashlib, zipfile, tomllib, urllib.request, pathlib, re
UA = {"User-Agent": "modpack-identifier/1.0", "Content-Type": "application/json"}
API = "https://api.modrinth.com/v2"
def req(path, body=None):
    r = urllib.request.Request(API + path, data=json.dumps(body).encode() if body else None, headers=UA)
    return json.load(urllib.request.urlopen(r, timeout=40))
def meta(p):
    out = {"ids": [], "side_only": None, "deps": [], "license": None}
    try:
        with zipfile.ZipFile(p) as z:
            t = tomllib.loads(z.read("META-INF/mods.toml").decode("utf-8", "replace"))
        out["license"] = t.get("license")
        out["side_only"] = t.get("clientSideOnly")
        for m in t.get("mods", []):
            out["ids"].append(m["modId"])
            out["displayTest"] = m.get("displayTest")
            out["name"] = m.get("displayName")
            for d in t.get("dependencies", {}).get(m["modId"], []):
                out["deps"].append([d.get("modId"), d.get("mandatory"), d.get("versionRange"), d.get("side")])
    except Exception as e: out["error"] = repr(e)
    return out
src, dst = map(pathlib.Path, sys.argv[1:3])
mods = []
for p in sorted(src.glob("*.jar"), key=lambda p: p.name.lower()):
    if p.name == "trade_hub-forge-1.20.1-1.1.2 (1).jar": continue
    b = p.read_bytes()
    mods.append({"file": p.name, "size": len(b), "sha1": hashlib.sha1(b).hexdigest(), "sha512": hashlib.sha512(b).hexdigest(), "jar": meta(p)})
found = req("/version_files", {"hashes": [m["sha1"] for m in mods], "algorithm": "sha1"})
ids = sorted({v["project_id"] for v in found.values()})
import urllib.parse
projs = {p["id"]: p for p in req("/projects?ids=" + urllib.parse.quote(json.dumps(ids)))}
for m in mods:
    v = found.get(m["sha1"])
    if v:
        p = projs[v["project_id"]]
        m["modrinth"] = {"project": p["id"], "slug": p["slug"], "title": p["title"], "version_id": v["id"], "version": v["version_number"],
            "client": p["client_side"], "server": p["server_side"], "license": p["license"]["id"], "loaders": v["loaders"], "mc": v["game_versions"]}
dst.write_text(json.dumps(mods, indent=1, ensure_ascii=False), encoding="utf-8")
print(len(mods), "mods;", len(found), "en Modrinth")
for m in mods:
    r = m.get("modrinth")
    print(("OK " if r else "-- ") + m["file"], "|", (f'{r["slug"]} c={r["client"]} s={r["server"]}' if r else f'{m["jar"].get("name")} lic={m["jar"]["license"]}'), "| test=", m["jar"].get("displayTest"), m["jar"].get("error", ""))
