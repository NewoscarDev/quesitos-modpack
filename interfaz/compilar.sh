#!/bin/bash
# Compila la interfaz de Quesitos y deja el .jar en pack/mods.
# Uso: JAVA_HOME=ruta_de_java_17 bash interfaz/compilar.sh CARPETA_DE_TRABAJO
# La primera vez descarga el kit oficial de Forge en esa carpeta y tarda unos minutos.
set -e
V=1.1.0; F=1.20.1-47.4.32; aqui="$(cd "$(dirname "$0")" && pwd)"; k="${1:?falta la carpeta de trabajo}/mdk"
if [ ! -f "$k/build.gradle" ]; then
  mkdir -p "$k"; u=https://maven.minecraftforge.net/net/minecraftforge/forge/$F/forge-$F-mdk.zip
  curl -sfo "$k/mdk.zip" $u; [ "$(curl -sf $u.sha1)" = "$(sha1sum < "$k/mdk.zip" | cut -c1-40)" ] || { echo "La descarga del kit no es correcta"; exit 1; }
  unzip -qo "$k/mdk.zip" -d "$k"
fi
sed -i "s/^version = .*/version = '$V'/; s/^group = .*/group = 'dev.quesitos'/; s/^base.archivesName = .*/base.archivesName = 'quesitos-interfaz'/; /filesMatching(\['META-INF\/mods.toml'/,/^    }/d" "$k/build.gradle"
sed -i 's/^mod_id=.*/mod_id=quesitos_interfaz/; s/^mod_name=.*/mod_name=Quesitos: interfaz/; s/^mod_license=.*/mod_license=MIT/; s/^mod_authors=.*/mod_authors=NewoscarDev/' "$k/gradle.properties"
rm -rf "$k/src/main"; mkdir -p "$k/src"; cp -r "$aqui/src/main" "$k/src/"
(cd "$k" && ./gradlew --no-daemon --console=plain build)
rm -f "$aqui"/../pack/mods/quesitos-interfaz-*.jar; cp "$k/build/libs/quesitos-interfaz-$V.jar" "$aqui/../pack/mods/"
echo "Listo: pack/mods/quesitos-interfaz-$V.jar"
