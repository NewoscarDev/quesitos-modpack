#!/bin/bash
# Compila la ventana que pregunta la memoria y la deja en pack/quesitos-ram.jar.
# Uso: JAVA_HOME=ruta_de_un_JDK_17_o_posterior bash ram/compilar.sh
set -e
r="$(cd "$(dirname "$0")/.." && pwd)"; t="$(mktemp -d)"
python - "$r" "$t" <<'PY'
import sys, pathlib, shutil
from PIL import Image, ImageEnhance
r, t = map(pathlib.Path, sys.argv[1:])
f = Image.open(r/"arte/menu-paisaje.png").convert("RGB"); an, al = f.size; h = round(an * 440 / 720)
f = f.crop((0, 0, an, min(al, h))) if h <= al else f.crop(((an - round(al * 720 / 440)) // 2, 0, (an + round(al * 720 / 440)) // 2, al))
ImageEnhance.Brightness(f.resize((1440, 880), Image.LANCZOS)).enhance(.8).save(t/"fondo.jpg", quality=86)
Image.open(r/"arte/png/logo.png").resize((752, 200), Image.LANCZOS).save(t/"logo.png")
for a, b in (("tablon-queso", "boton"), ("tablon-queso-luz", "boton-luz")): Image.open(r/f"arte/png/{a}.png").save(t/f"{b}.png")
Image.open(r/"arte/png/icono-512.png").resize((128, 128), Image.LANCZOS).save(t/"icono.png")
shutil.copy(r/"arte/fuentes/Andika-Regular.ttf", t/"letra.ttf"); shutil.copy(r/"arte/fuentes/Metamorphous-Regular.ttf", t/"titulo.ttf")
for l in ("OFL-Andika.txt", "LICENSE-Metamorphous.txt"): shutil.copy(r/"arte/fuentes"/l, t/l)
PY
"$JAVA_HOME/bin/javac" --release 17 -encoding UTF-8 -d "$t" "$r/ram/src/QuesitosRam.java"
"$JAVA_HOME/bin/jar" --create --file "$r/pack/quesitos-ram.jar" --main-class QuesitosRam --date 2026-01-01T00:00:00Z -C "$t" .
rm -rf "$t"; echo "Listo: pack/quesitos-ram.jar"
