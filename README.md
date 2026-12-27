# Quesitos

Modpack del servidor Quesitos: Minecraft Java 1.20.1 con Forge 47.4.32.

**¿Quieres jugar?** Sigue la [guía para jugadores](JUGADORES.md) y descarga [Quesitos.zip](https://github.com/NewoscarDev/quesitos-modpack/releases/latest/download/Quesitos.zip).

| Carpeta | Contenido |
|---|---|
| `pack/` | Lista de mods (packwiz). Los `.jar` se descargan de Modrinth y CurseForge |
| `manuales.json` | Mods que cada jugador descarga a mano porque su autor lo pide |
| `instalador/` | `zip.sh` crea `Quesitos.zip`: Prism oficial ya configurado. También está el código del antiguo `Quesitos.exe`, retirado porque varios antivirus lo marcaban por error |
| `interfaz/` | Mod propio (MIT) que viste el inventario, los cofres y el menú del juego. También reparte las teclas (`teclas.txt`), permite ver en la oscuridad y deja preparado el shader. `python arte/interfaz/interfaz.py` dibuja y `interfaz/compilar.sh` compila |
| `tab/` | Mod propio que dibuja la lista de jugadores (Tab) y viste los mensajes del chat con la temática de Quesitos. Solo cliente; se entrega ya compilado en `pack/mods/` |
| `ram/` | Ventana que pregunta la memoria antes de abrir el juego. Prism la ejecuta como orden envoltorio; va en `pack/quesitos-ram.jar`. `ram/compilar.sh` dibuja y compila |
| `silla/` | Mod propio que permite poner dos sillas a un dragón de Book of Dragons y llevar a otra persona detrás. Va en el servidor y en el cliente; se entrega ya compilado en `pack/mods/` |
| `launcher/` | Launcher propio basado en [Helios](https://github.com/dscalzi/HeliosLauncher) (MIT), en pausa |
| `arte/` | Logo, texturas y fuentes |
| `docs/` | Inventario de mods y capturas |

Shader: Complementary Reimagined, de [Complementary Development](https://www.complementary.dev), descargado de Modrinth sin modificar.

Cada mod pertenece a su autor. Quesitos no es un producto oficial de Minecraft ni está aprobado por Mojang o Microsoft, ni por Prism Launcher.
