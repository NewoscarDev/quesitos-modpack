# Cómo entrar a Quesitos

Necesitas Windows 10 u 11, una cuenta de Microsoft con **Minecraft Java comprado**, 8 GB de memoria (mejor 16) y unos 3 GB libres.

1. Descarga [**Quesitos.zip**](https://github.com/NewoscarDev/quesitos-modpack/releases/latest/download/Quesitos.zip). Haz clic derecho en él → **Extraer todo**, escribe `C:\` como destino y pulsa **Extraer**. Se crea la carpeta `C:\Quesitos`.
2. Descarga [**Obvious Bookshelves**](https://www.curseforge.com/minecraft/mc-mods/obvious-bookshelves/files/6210452) (su autor pide que cada uno lo baje de su página). Mueve ese archivo, sin abrirlo, a `C:\Quesitos\instances\Quesitos\.minecraft\mods`.
3. Entra en `C:\Quesitos` y abre **prismlauncher.exe**. Arriba a la derecha, en **Cuentas**, inicia sesión con tu cuenta de Microsoft.
4. Haz doble clic en **Quesitos** y espera a que se descarguen los mods. Cuando se abra el menú, pulsa **Entrar al servidor**.

**Las próximas veces:** abre `prismlauncher.exe` y haz doble clic en Quesitos. Los mods se actualizan solos. Para tenerlo a mano: clic derecho en `prismlauncher.exe` → **Enviar a → Escritorio (crear acceso directo)**.

**¿Ya lo tenías instalado con Quesitos.exe?** No hace falta repetir nada. Si el antivirus te ha borrado ese programa, tu juego sigue en `%LOCALAPPDATA%\Quesitos\prism`: abre ahí `prismlauncher.exe`.

## Memoria (RAM)

Antes de abrirse el juego sale una ventana para elegir cuánta memoria usa. Mueve la barra y pulsa **Jugar**. La próxima vez sale con lo que elegiste y, si no tocas nada, empieza sola a los 15 segundos. Si cierras la ventana, el juego no se abre.

**Si ya tenías Quesitos de antes:** el menú del juego te preguntará si quieres activarla. Pulsa **Sí, activar**, cierra el juego y cierra también Prism. Desde la siguiente vez ya sale.

## Teclas

La primera vez que abres el juego, Quesitos reparte las teclas de todos los mods para que no se pisen. Si ya habías cambiado alguna, se respeta. Puedes cambiarlas cuando quieras en **Opciones → Controles**: las actualizaciones no te las tocan.

Lo de siempre no cambia: WASD, Espacio, Mayús, Ctrl, E, Q, F, T, Tab y del 1 al 9.

| Tecla | Para qué |
|---|---|
| **V** (mantener) / **N** | Hablar / silenciar el micrófono |
| **M** | Mapa grande |
| **B** | Mochila |
| **G** | Accesorios (Curios) |
| **I** | Accesorios del Aether |
| **H** | Comercio (Trade Hub) |
| **P** | Tu grupo y tus terrenos |
| **R** / **U** | En los menús: receta y usos del objeto señalado |
| **L** | Ver en la oscuridad: encender o apagar. Al abrir el juego empieza apagado |
| **K** / **O** | Encender o apagar los shaders / elegir otros o cambiar sus ajustes |
| **C**, **X**, **Z** | Sobre el dragón: segunda habilidad, agarrar y fijar objetivo |
| **Y** / **J** (dos veces) | Inventario del dragón / bajarte |
| **Flechas** | Arriba: ampliar el minimapa. Abajo: lista de puntos. Derecha: punto nuevo. Izquierda: herramienta de la mochila |
| **Coma** | Ordenar inventario (también con la rueda del ratón) |
| **Botón lateral del ratón** | Señalar un sitio a los demás |
| **F6** / **F7** | Modo foto / compartir captura |
| **F8** / **F9** | Ajustes del chat de voz / apagarlo |
| **Menos del teclado numérico** | Progresos (antes, la L) |
| **Inicio** / **Fin** | Historial de muertes / ajustes de la paravela |
| **6 a 9 del teclado numérico** | Silbidos para tus perros |

En Controles verás algunas en rojo, como el clic izquierdo o Mayús. Es normal: el juego marca cualquier tecla repetida aunque las dos acciones no puedan coincidir, como atacar a pie y atacar montado en el dragón.

## Shaders

Pulsa **K** para encenderlos o apagarlos. Vienen con **Complementary Reimagined**, de [Complementary Development](https://www.complementary.dev), ajustado para que los minerales brillen a oscuras. El carbón y los minerales de otros mods no brillan.

Gastan mucho: si el juego va a tirones, pulsa **K** otra vez. También puedes pulsar **O**, entrar en los ajustes del shader y elegir un perfil más bajo.

## Añadir tus propios mods

1. En el juego, entra en **Opciones** y pulsa **Mis mods extra**. Se abre tu carpeta de mods.
2. Copia ahí tus archivos `.jar`. Tienen que ser para **Forge 1.20.1**. No borres los que ya hay.
3. Cierra el juego y ábrelo otra vez.

Las actualizaciones no borran los que añadas. Usa mods que solo cambien cosas en tu pantalla (minimapas, rendimiento, sonidos): los que añaden bloques, objetos o criaturas no funcionan si el servidor no los tiene. No añadas OptiFine: choca con Embeddium y Oculus. Los shaders van en la carpeta `shaderpacks`, que está al lado.

## Si algo falla

Tu carpeta de Quesitos es `C:\Quesitos`, o `%LOCALAPPDATA%\Quesitos\prism` si lo instalaste con el antiguo Quesitos.exe.

- **Salta el antivirus:** no lo desactives. Comprueba que descargaste el archivo del enlace de esta página y dinos qué archivo y qué nombre de virus aparece.
- **El juego no abre desde que añadiste un mod:** quita ese mod de `instances\Quesitos\.minecraft\mods`, dentro de tu carpeta de Quesitos.
- **No se puede conectar o «Unknown host»:** el servidor está apagado. Pregunta en Discord.
- **Se abrió con la cuenta equivocada:** abre `prismlauncher.exe` y cámbiala arriba a la derecha.
- **Al entrar se queda quieto:** la primera vez de cada sesión tarda entre 10 y 20 segundos. Espera sin cerrarlo. Si Windows avisa de que «no responde», elige **Esperar a que el programa responda**.
- **Va a tirones:** prueba con más memoria en la ventana que sale antes de jugar. También se cambia en Prism: clic derecho en Quesitos → **Editar → Configuración → Memoria**, si no usas esa ventana.
- **Desinstalar:** borra tu carpeta de Quesitos y el icono. Ahí están también tus capturas y ajustes.

El juego se abre con [Prism Launcher](https://prismlauncher.org), un programa libre. Quesitos no es un producto oficial de Minecraft ni está aprobado por Mojang o Microsoft, ni por Prism Launcher.
