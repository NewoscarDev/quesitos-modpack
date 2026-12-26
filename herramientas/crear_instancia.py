"""Crea el .zip importable en Prism.
Uso: crear_instancia.py URL_pack.toml bootstrap.jar salida.zip"""
import sys, json, zipfile, pathlib, tomllib
url, boot, out = sys.argv[1], pathlib.Path(sys.argv[2]), pathlib.Path(sys.argv[3])
SERVIDOR = "quesitos.seedloaf.gg"
pack = tomllib.loads((pathlib.Path(__file__).resolve().parent.parent / "pack/pack.toml").read_text(encoding="utf-8"))
v = pack["versions"]
mmc = {"formatVersion": 1, "components": [
    {"uid": "net.minecraft", "version": v["minecraft"], "important": True},
    {"uid": "net.minecraftforge", "version": v["forge"]}]}
cfg = f"""[General]
ConfigVersion=1.3
InstanceType=OneSix
name=Quesitos
iconKey=default
OverrideCommands=true
PreLaunchCommand="\\"$INST_JAVA\\" -jar packwiz-installer-bootstrap.jar {url}"
OverrideMemory=true
MinMemAlloc=1024
MaxMemAlloc=6144
JoinServerOnLaunch=true
JoinServerOnLaunchAddress={SERVIDOR}
"""
out.parent.mkdir(parents=True, exist_ok=True)
with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
    z.writestr("instance.cfg", cfg)
    z.writestr("mmc-pack.json", json.dumps(mmc, indent=4))
    z.write(boot, ".minecraft/packwiz-installer-bootstrap.jar")
print(out, out.stat().st_size, "bytes")
