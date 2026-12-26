"""Genera docs/MODS.md a partir de docs/mods.json."""
import json, pathlib
d = pathlib.Path(__file__).resolve().parent.parent / "docs"
mods = json.loads((d / "mods.json").read_text(encoding="utf-8"))
def lado(r):
    if not r: return "por confirmar"
    if r["server"] == "unsupported": return "cliente"
    if r["client"] == "unsupported": return "servidor"
    return "ambos"
def esc(s): return str(s).replace("|", "/")
L = ["# Mods del cliente de Quesitos", "", f"{len(mods)} mods (sin contar el Trade Hub duplicado). Identificados por SHA-1.",
     "El lado es el que declara Modrinth; «por confirmar» = no está en Modrinth con ese hash exacto y falta buscarlo en CurseForge.", "",
     "| Mod | Versión / archivo | Origen | Lado |", "|---|---|---|---|"]
for m in mods:
    r = m.get("modrinth")
    n = r["title"] if r else m["jar"].get("name") or m["file"]
    v = f'{r["version"]} (`{m["file"]}`)' if r else f'`{m["file"]}`'
    o = f'[Modrinth](https://modrinth.com/mod/{r["slug"]}/version/{r["version_id"]})' if r else "CurseForge (pendiente)"
    L.append(f"| {esc(n)} | {esc(v)} | {o} | {lado(r)} |")
(d / "MODS.md").write_text("\n".join(L) + "\n", encoding="utf-8", newline="\n")
from collections import Counter
print(Counter(lado(m.get("modrinth")) for m in mods))
