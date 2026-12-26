"""Escribe el menú de FancyMenu dentro de pack/config.
Uso: python arte/menu/generar.py OPCIONES_DE_FANCYMENU.txt OPCIONES_DE_DRIPPY.txt
(los options.txt creados por los propios mods; sirven los que ya hay en pack/config)

Las medidas están en píxeles de una pantalla de 1920 x 1080. FancyMenu escala todo a la vez,
así que el menú se ve igual con cualquier resolución y escala de interfaz."""
import json, pathlib, re, sys
raiz = pathlib.Path(__file__).resolve().parents[2]
version = re.search(r'^version = "(.+)"', (raiz / "pack/pack.toml").read_text(encoding="utf-8"), re.M)[1]
destino = raiz / "pack/config/fancymenu"
SERVIDOR = "quesitos.seedloaf.gg"
IMG = "[source:local]/config/fancymenu/assets/quesitos/"
partes = ["type = fancymenu_layout\n"]
dato = lambda n: '{"placeholder":"%s"}' % n

def bloque(tipo, **p):
    partes.append(tipo + " {\n" + "".join(f"  {k} = {v}\n" for k, v in p.items()) + "}\n")

ORIGEN = {"top-right": (1920, 0), "top-centered": (960, 0), "mid-centered": (960, 540), "mid-left": (0, 540), "bottom-left": (0, 1080), "bottom-right": (1920, 1080)}
def elemento(tipo, ident, x0, y0, w, h, condicion=None, ancla="mid-left", **extra):
    """x0, y0: esquina superior izquierda. FancyMenu guarda su distancia al ancla
    (sin sticky_anchor no descuenta el tamaño de la pieza)."""
    ox, oy = ORIGEN[ancla]
    p = {"element_type": tipo, "instance_identifier": ident, "anchor_point": ancla, "sticky_anchor": "false", "x": round((x0 - ox) / 2), "y": round((y0 - oy) / 2),
         "width": round(w / 2), "height": round(h / 2), "stay_on_screen": "false", "should_be_affected_by_decoration_overlays": "false"}
    if condicion:
        c, r = ident + "-cond", ident + "-req"
        p["element_loading_requirement_container_identifier"] = c
        p[f"[loading_requirement_container_meta:{c}]"] = f"[groups:][instances:{r};]"
        p[f"[loading_requirement:fancymenu_loading_requirement_is_server_online][requirement_mode:{condicion}][req_id:{r}]"] = SERVIDOR
    p.update(extra); bloque("element", **p)

def boton(ident, x, y, w, h, accion, valor=""):
    b, a = ident + "-bloque", ident + "-accion"
    elemento("custom_button", ident, x, y, w, h, label="", backgroundnormal=f"{IMG}{ident}.png", backgroundhovered=f"{IMG}{ident}-luz.apng",
             background_texture_inactive=f"{IMG}{ident}.png",      # sin ella usa la general de los ajustes y estira mal el botón
             button_element_executable_block_identifier=b, navigatable="true",
             **{f"[executable_block:{b}][type:generic]": f"[executables:{a};]", f"[executable_action_instance:{a}][action_type:{accion}]": valor})

def texto(ident, x, y, w, h, contenido, escala, **k):
    elemento("text_v2", ident, x, y, w, h, source_mode="direct", source=contenido, scale=escala, interactable="false",
             parse_markdown="false", auto_line_wrapping="false", user_scrolling="false", **k)

def pantalla(ident, fondo=None, detras="false"):
    """Empieza el diseño de una pantalla. Con fondo, sus medidas son de 1920 x 1080; sin él, sigue la escala que elija el jugador."""
    partes[:] = ["type = fancymenu_layout\n"]
    bloque("layout-meta", identifier=ident, render_custom_elements_behind_vanilla=detras, last_edited_time=0, is_enabled="true",
           randommode="false", randomgroup=1, randomonlyfirsttime="false", layout_index=0, widget_identifier_revision=2,
           **({"custom_menu_title": ""} if fondo else {}))      # vacío = sin título; en las pantallas del juego hay que dejar el suyo
    if not fondo: return
    bloque("customization", action="setscale", scale="2.0")
    bloque("customization", action="autoscale", basewidth=1920, baseheight=1080)
    bloque("menu_background", background_type="image", instance_identifier="fondo", show_background="true", image_path=IMG + fondo)
    bloque("customization", action="backgroundoptions", keepaspectratio="true")
pantalla("quesitos_menu", "fondo.jpg")

POS = json.loads((raiz / "arte/menu/posiciones.json").read_text(encoding="utf-8"))
def sitio(n):
    x0, y0, x1, y1 = POS[n]
    return x0, y0, x1 - x0, y1 - y0
def imagen(ident, archivo, donde, condicion=None, ancla="mid-left"):
    elemento("image", ident, *sitio(donde), condicion, ancla, source=IMG + archivo)
def jugadores(parte):  # el servidor responde "3/20"; 0 = conectados, 1 = máximo
    total = '{"placeholder":"serverplayercount","values":{"ip":"%s"}}' % SERVIDOR
    return '{"placeholder":"split_text","values":{"input":"%s","regex":"/","max_parts":"2","split_index":"%d"}}' % (total, parte)

# Lo que va pegado al paisaje: FancyMenu lo amplía hasta llenar la ventana, así que estas piezas hacen la misma cuenta
def cuenta(expresion): return '{"placeholder":"calc","values":{"expression":"%s","decimal":"false"}}' % expresion
GW, GH = dato("guiwidth"), dato("guiheight")
AMPLIA = f"(({GW}/960+{GH}/540+abs({GW}/960-{GH}/540))/2)"      # la mayor de las dos
def en_paisaje(tipo, ident, x0, y0, x1, y1, **k):
    elemento(tipo, ident, x0, y0, x1 - x0, y1 - y0, advanced_posx=cuenta(f"{GW}/2+({(x0 - 960) / 2})*{AMPLIA}"), advanced_posy=cuenta(f"{GH}/2+({(y0 - 540) / 2})*{AMPLIA}"),
             advanced_width=cuenta(f"{(x1 - x0) / 2}*{AMPLIA}"), advanced_height=cuenta(f"{(y1 - y0) / 2}*{AMPLIA}"), **k)
VIDA = json.loads((raiz / "arte/menu/vida.json").read_text(encoding="utf-8"))
for n, sitio_vida in VIDA.items(): en_paisaje("image", n, *sitio_vida, source=f"{IMG}vida/{n}.apng")
en_paisaje("image", "losa", *POS["losa"], source=IMG + "losa.png")
en_paisaje("player_entity_v2", "vikingo", 1336, 534, 1536, 924, copy_client_player="true", showname="true", head_follows_mouse="true", body_follows_mouse="true", player_pose="standing")
bloque("decoration_overlay", overlay_type="fireflies", instance_identifier="luciernagas", show_decoration_overlay="true", decoration_overlay_layers="only_background",
       firefly_landing="false", firefly_follow_mouse="true")

imagen("logo", "logo.png", "logo")
imagen("cadenas", "cadenas.png", "cadenas")
imagen("estado", "estado.png", "estado", "if")
imagen("conectados", "n/" + jugadores(0) + ".png", "n", "if")
imagen("maximo", "m/" + jugadores(1) + ".png", "m", "if")
imagen("estado-apagado", "estado-apagado.png", "estado", "if_not")
boton("entrar", *sitio("entrar"), "joinserver", SERVIDOR)
boton("opciones", *sitio("opciones"), "opengui", "options_screen")
boton("salir", *sitio("salir"), "quitgame")
imagen("version", "version.png", "version", ancla="bottom-left")
imagen("gracias", "gracias.png", "gracias", ancla="bottom-right")
texto("copyright", 1590, 1064, 320, 14, "Copyright Mojang AB. Do not distribute!", 0.75, ancla="bottom-right")

(destino / "customization").mkdir(parents=True, exist_ok=True)
def escribir(ruta, t): (destino / ruta).write_text(t, encoding="utf-8", newline="\n")
def guardar(nombre): escribir(f"customization/{nombre}.txt", "\n".join(partes))
guardar("quesitos_menu")

# --- Pantalla de carga: segunda mitad (la primera la dibuja el módulo de Drippy con las opciones de abajo) ---
CARGA = "de.keksuccino.drippyloadingscreen.customization.DrippyOverlayScreen"
AJUSTES = "net.minecraft.client.gui.screens.OptionsScreen"
ANCHO, ALTO, MEMORIA, BARRA = 896, 40, 40, 780          # píxeles de 1920 x 1080; en el juego se dividen entre 4
pantalla(CARGA, "paisaje.jpg")
for vieja in ("mojang_logo", "progress_bar"):
    bloque("vanilla_button", element_type="vanilla_button", instance_identifier=vieja, anchor_point="vanilla", x=0, y=0, width=0, height=0, is_hidden="true")
def barra(ident, y, relleno, valor, letrero):
    elemento("progress_bar", ident, 960 - ANCHO // 2, y, ANCHO, ALTO, ancla="top-centered", bar_texture=f"{IMG}ui/{relleno}.png", background_texture=f"{IMG}ui/barra.png",
             direction="right", value_mode="percentage", progress_source=valor, smooth_filling_animation="true")
    elemento("text_v2", ident + "-texto", 960 - ANCHO // 2, y + ALTO + 4, ANCHO, 60, ancla="top-centered", source_mode="direct", source=f"^^^%n%{letrero}%n%^^^", scale="2.0",
             interactable="false", parse_markdown="true", auto_line_wrapping="false", user_scrolling="false")
barra("memoria", MEMORIA, "barra-memoria", dato("percentram"), f'Memoria: {dato("usedram")}/{dato("maxram")} MB ({dato("percentram")}%)')
barra("carga", BARRA, "barra-queso", dato("game_loading_progress"), f'Abriendo Quesitos... {dato("game_loading_progress")}%')
elemento("image", "forge", 1920 - 16 - 340, 1080 - 56, 340, 44, ancla="bottom-right", source=IMG + "ui/forge.png")
guardar("quesitos_carga")

# --- Opciones: adornos a los lados del título. El fondo y los botones de todas las pantallas van en las opciones generales ---
pantalla(AJUSTES)
elemento("image", "adorno-izq", 960 - 2 * 96, 2 * 15, 2 * 60, 2 * 9, ancla="top-centered", source=IMG + "ui/adorno-izq.png")
elemento("image", "adorno-der", 960 + 2 * 36, 2 * 15, 2 * 60, 2 * 9, ancla="top-centered", source=IMG + "ui/adorno-der.png")
# Botón para que cada jugador añada sus propios mods: abre su carpeta. Usa la madera general de los demás botones
elemento("custom_button", "mis-mods", 1920 - 2 * 108, 2 * 8, 2 * 100, 2 * 20, ancla="top-right", label="Mis mods extra", navigatable="true",
         description="Abre la carpeta de mods. Deja ahí los tuyos (.jar de Forge 1.20.1)%n%y vuelve a abrir el juego. No borres los que ya hay.",
         button_element_executable_block_identifier="mis-mods-bloque", **{"[executable_block:mis-mods-bloque][type:generic]": "[executables:mis-mods-accion;]",
         "[executable_action_instance:mis-mods-accion][action_type:open_file_folder_in_game_dir]": "/mods"})
guardar("quesitos_opciones")

# --- Error de conexión: una sombra para que el mensaje se lea ---
ERROR = "net.minecraft.client.gui.screens.DisconnectedScreen"
pantalla(ERROR, detras="true")
elemento("image", "sombra", 960 - 300, 540 - 124, 600, 160, ancla="mid-centered", source=IMG + "ui/sombra.png")
guardar("quesitos_error")
escribir("customizablemenus.txt", "type = customizablemenus\n\n" + "\n".join(f"{c} {{\n}}\n" for c in (CARGA, AJUSTES, ERROR)))

escribir("custom_gui_screens.txt", """type = custom_gui_screens

overridden_screens {
  title_screen = quesitos_menu
}

custom_gui {
  identifier = quesitos_menu
  title = 
  allow_esc = false
  transparent_world_background = true
  transparent_world_background_overlay = false
  pause_game = true
  popup_mode = false
  popup_mode_background_overlay = false
}
""")
def opciones(origen, ruta, cambios):
    o = pathlib.Path(origen).read_text(encoding="utf-8")
    for clave, valor in cambios.items():
        o, n = re.subn(rf"^(\w:{clave} = )'.*?';", lambda m: f"{m[1]}'{valor}';", o, flags=re.M)
        assert n == 1, clave
    ruta.parent.mkdir(parents=True, exist_ok=True); ruta.write_text(o, encoding="utf-8", newline="\n")

ui = lambda n: f"{IMG}ui/{n}.png"
bordes = lambda pieza, n: {f"{pieza}_nine_slice": "true"} | {f"{pieza}_nine_slice_border_{l}": n for l in ("top", "right", "bottom", "left")}
antes = [IMG + n for n in ("paisaje.jpg", "entrar-luz.apng", "opciones-luz.apng", "salir-luz.apng", *(f"vida/{n}.apng" for n in VIDA))] + [ui(n) for n in ("barra", "barra-queso", "barra-memoria", "forge")]
opciones(sys.argv[1], destino / "options.txt", {
    "modpack_mode": "true", "show_customization_overlay": "false", "custom_window_title": "Quesitos", "play_vanilla_menu_music": "false",
    "show_custom_window_icon": "true", "custom_window_icon_16": "/config/fancymenu/assets/quesitos/icono/16.png", "custom_window_icon_32": "/config/fancymenu/assets/quesitos/icono/32.png",
    "preload_resources": "".join(r + "%!source_end!%" for r in antes),
    "global_menu_background_texture": IMG + "paisaje.jpg", "global_menu_background_preserve_aspect_ratio": "true",
    "global_button_background_normal": ui("boton"), "global_button_background_hover": ui("boton-luz"), "global_button_background_inactive": ui("boton-apagado"),
    "global_button_label_hover_color": "#FFE9A8", "global_slider_label_hover_color": "#FFE9A8",
    "global_slider_background": ui("deslizador"), "global_slider_handle_normal": ui("tirador"), "global_slider_handle_hover": ui("tirador-luz"), "global_slider_handle_inactive": ui("tirador"),
    **bordes("global_button_background", 6), **bordes("global_slider_background", 6)})

LOCAL = "/config/fancymenu/assets/quesitos/"
opciones(sys.argv[2], raiz / "pack/config/drippyloadingscreen/options.txt", {"early_loading_" + k: v for k, v in {
    "window_title": "Quesitos", "background_texture_path": LOCAL + "paisaje.jpg", "hide_logo": "true",
    "bar_width": ANCHO // 4, "bar_height": ALTO // 4, "bar_position_offset_y": (BARRA + ALTO // 2) // 4 - 224,      # 224 = altura normal de la barra (83,25 %)
    "bar_background_texture_path": LOCAL + "ui/barra.png", "bar_progress_texture_path": LOCAL + "ui/barra-queso.png",
    "bar_show_text": "true", "bar_text": "Abriendo Quesitos... {progress}%",
    "hide_memory_indicator": "false", "memory_indicator_width": ANCHO // 4, "memory_indicator_height": ALTO // 4,
    "memory_indicator_position_offset_x": 0, "memory_indicator_position_offset_y": MEMORIA // 4, "memory_indicator_text": "Memoria: {used}/{max} MB ({usage}%)",
    "memory_indicator_background_texture_path": LOCAL + "ui/barra.png", "memory_indicator_fill_texture_path": LOCAL + "ui/barra-memoria.png",
    "bottom_right_watermark_texture_path": LOCAL + "ui/forge.png", "bottom_right_watermark_width": 85, "bottom_right_watermark_height": 11,
    "bottom_right_watermark_position_offset_x": -4, "bottom_right_watermark_position_offset_y": -3}.items()})
