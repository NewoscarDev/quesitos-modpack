#!/bin/bash
# Crea dist/Quesitos.zip: Prism oficial (firmado) ya configurado, para no depender de un .exe propio sin firmar.
# Uso: bash instalador/zip.sh CARPETA_DE_TRABAJO
set -e
aqui="$(cd "$(dirname "$0")" && pwd)"; t="${1:?falta la carpeta de trabajo}"; mkdir -p "$t" "$aqui/dist"
V=12.0.0; SHA=5bbcca31731ec5e267e8492899f51f983b4ee2ba79e220d1ba467c651073e593
[ -f "$t/prism.zip" ] || curl -sfL -o "$t/prism.zip" "https://github.com/PrismLauncher/PrismLauncher/releases/download/$V/PrismLauncher-Windows-MinGW-w64-Portable-$V.zip"
echo "$SHA  $t/prism.zip" | sha256sum -c --quiet
python -I - "$aqui" "$t/prism.zip" <<'PY'
import sys, zipfile, pathlib
aqui, prism = pathlib.Path(sys.argv[1]), sys.argv[2]
web = 'https://newoscardev.github.io/quesitos-modpack/'
i = 'instances/Quesitos/'; m = i + '.minecraft/'
poner = {
 'prismlauncher.cfg': '[General]\nConfigVersion=1.3\nLanguage=es\nApplicationTheme=dark\nIconTheme=flat_white\nAutomaticJavaDownload=true\nAutomaticJavaSwitch=true\nUserAskedAboutAutomaticJavaDownload=true\nSelectedInstance=Quesitos\n',
 # La memoria la pregunta quesitos-ram.jar antes de abrir el juego; 4 GB es solo por si esa ventana fallara.
 i + 'instance.cfg': '[General]\nConfigVersion=1.3\nInstanceType=OneSix\nname=Quesitos\niconKey=quesitos\nOverrideCommands=true\nPreLaunchCommand="\\"$INST_JAVA\\" -jar packwiz-installer-bootstrap.jar ' + web + 'pack/pack.toml"\nWrapperCommand="\\"$INST_JAVA\\" -Xmx96m -jar \\"$INST_MC_DIR/quesitos-ram.jar\\""\nOverrideMemory=true\nMinMemAlloc=1024\nMaxMemAlloc=4096\nJoinServerOnLaunch=false\n',
 i + 'mmc-pack.json': '{"formatVersion":1,"components":[{"uid":"net.minecraft","version":"1.20.1","important":true},{"uid":"net.minecraftforge","version":"47.4.32"}]}',
 'LICENCIAS.txt': 'Prism Launcher 12.0.0 se incluye sin modificar (GPL-3.0). Codigo: https://github.com/PrismLauncher/PrismLauncher/tree/12.0.0\npackwiz-installer-bootstrap (MIT): https://github.com/packwiz/packwiz-installer-bootstrap\nQuesitos no es un producto oficial de Minecraft ni de Prism Launcher.\n',
}
with zipfile.ZipFile(prism) as a, zipfile.ZipFile(aqui/'dist/Quesitos.zip', 'w', zipfile.ZIP_DEFLATED) as z:
    for n in a.namelist():
        if not n.endswith('/'): z.writestr('Quesitos/' + n, a.read(n))
    for n, t in poner.items(): z.writestr('Quesitos/' + n, t.encode())
    z.write(aqui/'recursos/packwiz-installer-bootstrap.jar', 'Quesitos/' + m + 'packwiz-installer-bootstrap.jar')
    z.write(aqui.parent/'arte/png/icono-512.png', 'Quesitos/icons/quesitos.png')
    z.writestr('Quesitos/' + m + 'mods/', b'')
print('Listo: instalador/dist/Quesitos.zip')
PY
