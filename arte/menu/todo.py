"""Rehace todas las imágenes y pantallas del menú, actualiza la lista de archivos del modpack y comprueba que no falta nada.
Uso: python arte/menu/todo.py RUTA_DE_PACKWIZ     (con --revisar solo comprueba)"""
import pathlib, re, subprocess, sys
raiz = pathlib.Path(__file__).resolve().parents[2]; pack = raiz / "pack"
if "--revisar" not in sys.argv:
    py = lambda *a: subprocess.run([sys.executable, *a], cwd=raiz, check=True)
    for n in ("fondos", "piezas", "botones", "vida"): py(f"arte/menu/{n}.py")
    py("arte/menu/generar.py", "pack/config/fancymenu/options.txt", "pack/config/drippyloadingscreen/options.txt")
    subprocess.run([sys.argv[1], "refresh"], cwd=pack, check=True)
lista = set(re.findall(r'^file = "(.+)"', (pack / "index.toml").read_text(encoding="utf-8"), re.M))
hay = {f.relative_to(pack).as_posix() for f in pack.rglob("*") if f.is_file()} - {"pack.toml", "index.toml", ".packwizignore"}
fallos = [f"no está en la lista: {f}" for f in sorted(hay - lista)] + [f"en la lista pero no existe: {f}" for f in sorted(lista - hay)]
for f in pack.glob("config/**/*.txt"):
    for r in set(re.findall(r"/config/fancymenu/assets/quesitos/[\w./-]+\.(?:png|apng|jpg)", f.read_text(encoding="utf-8"))):
        if r[1:] not in lista: fallos.append(f"{f.name} usa una imagen que falta: {r}")
print("\n".join(fallos) or f"Todo correcto: {len(lista)} archivos"); sys.exit(bool(fallos))
