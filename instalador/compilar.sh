#!/bin/sh
# Crea dist/Quesitos.exe con el compilador que ya trae Windows.
cd "$(dirname "$0")" && mkdir -p dist
MSYS_NO_PATHCONV=1 /c/Windows/Microsoft.NET/Framework64/v4.0.30319/csc.exe /nologo /codepage:65001 /optimize /target:winexe /out:dist/Quesitos.exe \
  /win32icon:recursos/quesitos.ico /win32manifest:app.manifest \
  /r:System.IO.Compression.dll /r:System.IO.Compression.FileSystem.dll /r:System.Web.Extensions.dll /r:Microsoft.CSharp.dll \
  /res:recursos/quesitos.ico,quesitos.ico /res:recursos/packwiz-installer-bootstrap.jar,packwiz-installer-bootstrap.jar \
  /res:../arte/fuentes/Metamorphous-Regular.ttf,Metamorphous.ttf /res:../arte/png/logo.png,logo.png /res:../arte/png/icono-512.png,icono.png \
  /res:../arte/png/tablon-queso.png,tablon-queso.png /res:../arte/png/tablon-queso-luz.png,tablon-queso-luz.png \
  Instalacion.cs Ventana.cs
