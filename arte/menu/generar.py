"""Escribe el menú de FancyMenu dentro de pack/config.
Uso: python arte/menu/generar.py OPCIONES_DE_FANCYMENU.txt (un options.txt creado por el propio mod)

Las medidas están en píxeles de una pantalla de 1920 x 1080. FancyMenu escala todo a la vez,
así que el menú se ve igual con cualquier resolución y escala de interfaz."""
import json, pathlib, re, sys
raiz = pathlib.Path(__file__).resolve().parents[2]
version = re.search(r'^version = "(.+)"', (raiz / "pack/pack.toml").read_text(encoding="utf-8"), re.M)[1]
destino = raiz / "pack/config/fancymenu"
SERVIDOR = "quesitos.seedloaf.gg"
IMG = "[source:local]/config/fancymenu/assets/quesitos/"
partes = ["type = fancymenu_layout\n"]

def bloque(tipo, **p):
    partes.append(tipo + " {\n" + "".join(f"  {k} = {v}\n" for k, v in p.items()) + "}\n")

def elemento(tipo, ident, x, cy, w, h, condicion=None, ancla="mid-left", **extra):
    """x: borde izquierdo; cy: centro vertical. Con otra ancla, x y cy son desplazamientos."""
    dy = cy - 540 if ancla == "mid-left" else cy
    p = {"element_type": tipo, "instance_identifier": ident, "anchor_point": ancla, "x": round(x / 2), "y": round(dy / 2),
         "width": round(w / 2), "height": round(h / 2), "stay_on_screen": "false", "should_be_affected_by_decoration_overlays": "false"}
    if condicion:
        c, r = ident + "-cond", ident + "-req"
        p["element_loading_requirement_container_identifier"] = c
        p[f"[loading_requirement_container_meta:{c}]"] = f"[groups:][instances:{r};]"
        p[f"[loading_requirement:fancymenu_loading_requirement_is_server_online][requirement_mode:{condicion}][req_id:{r}]"] = SERVIDOR
    p.update(extra); bloque("element", **p)

def boton(ident, x, cy, w, h, accion, valor=""):
    b, a = ident + "-bloque", ident + "-accion"
    elemento("custom_button", ident, x, cy, w, h, label="", backgroundnormal=f"{IMG}{ident}.png", backgroundhovered=f"{IMG}{ident}-luz.png",
             button_element_executable_block_identifier=b, navigatable="true",
             **{f"[executable_block:{b}][type:generic]": f"[executables:{a};]", f"[executable_action_instance:{a}][action_type:{accion}]": valor})

def texto(ident, x, cy, w, h, contenido, escala, **k):
    elemento("text_v2", ident, x, cy, w, h, source_mode="direct", source=contenido, scale=escala, interactable="false",
             parse_markdown="false", auto_line_wrapping="false", user_scrolling="false", **k)

bloque("layout-meta", identifier="quesitos_menu", render_custom_elements_behind_vanilla="false", last_edited_time=0, is_enabled="true",
       randommode="false", randomgroup=1, randomonlyfirsttime="false", layout_index=0, custom_menu_title="")
bloque("customization", action="setscale", scale="2.0")
bloque("customization", action="autoscale", basewidth=1920, baseheight=1080)
bloque("menu_background", background_type="image", instance_identifier="fondo", show_background="true", image_path=IMG + "fondo.jpg")
bloque("customization", action="backgroundoptions", keepaspectratio="true")

POS = json.loads((raiz / "arte/menu/posiciones.json").read_text(encoding="utf-8"))
def sitio(n, ancla="mid-left"):
    """Traduce la caja de la pieza (x0, y0, x1, y1) a x, y, ancho y alto respecto a su ancla."""
    x0, y0, x1, y1 = POS[n]
    if ancla == "bottom-right": return x1 - 1920, y1 - 1080, x1 - x0, y1 - y0
    if ancla == "bottom-left": return x0, y1 - 1080, x1 - x0, y1 - y0
    return x0, (y0 + y1) / 2, x1 - x0, y1 - y0
def imagen(ident, archivo, donde, condicion=None, ancla="mid-left"):
    elemento("image", ident, *sitio(donde, ancla), condicion, ancla, source=IMG + archivo)
def jugadores(parte):  # el servidor responde "3/20"; 0 = conectados, 1 = máximo
    total = '{"placeholder":"serverplayercount","values":{"ip":"%s"}}' % SERVIDOR
    return '{"placeholder":"split_text","values":{"input":"%s","regex":"/","max_parts":"2","split_index":"%d"}}' % (total, parte)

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
texto("copyright", -8, -2, 330, 16, "Copyright Mojang AB. Do not distribute!", 0.75, ancla="bottom-right")

(destino / "customization").mkdir(parents=True, exist_ok=True)
def escribir(ruta, t): (destino / ruta).write_text(t, encoding="utf-8", newline="\n")
escribir("customization/quesitos_menu.txt", "\n".join(partes))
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
o = pathlib.Path(sys.argv[1]).read_text(encoding="utf-8")
for clave, valor in {"modpack_mode": "true", "show_customization_overlay": "false", "custom_window_title": "Quesitos"}.items():
    o, n = re.subn(rf"^(\w:{clave} = )'.*?';", rf"\g<1>'{valor}';", o, flags=re.M)
    assert n == 1, clave
escribir("options.txt", o)
