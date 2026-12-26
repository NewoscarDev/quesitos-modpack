"""Recorta el menú aprobado y crea las imágenes que usa el juego.
Uso: python arte/menu/piezas.py    (necesita opencv, numpy y pillow)

menu-completo.png  la imagen aprobada, con la interfaz pintada
menu-paisaje.png   el fondo del menú, sin interfaz
Deja en pack/config/fancymenu/assets/quesitos/ las piezas y en arte/menu/posiciones.json su sitio (en 1920 x 1080)."""
import json, pathlib, re, shutil
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont
raiz = pathlib.Path(__file__).resolve().parents[2]
sal = raiz / "pack/config/fancymenu/assets/quesitos"
version = re.search(r'^version = "(.+)"', (raiz / "pack/pack.toml").read_text(encoding="utf-8"), re.M)[1]
leer = lambda n: cv2.imdecode(np.fromfile(raiz / "arte" / n, np.uint8), cv2.IMREAD_COLOR)
A, B = leer("menu-completo.png"), leer("menu-paisaje.png")
H, W = A.shape[:2]; FX, FY = 1920 / W, 1080 / H
FUENTE = str(raiz / "arte/fuentes/Andika-Regular.ttf")
CREMA = (246, 240, 226, 255)

SILUETAS = {
 "logo": [(190,85),(240,65),(385,15),(440,75),(475,30),(590,35),(605,70),(665,48),(742,140),(700,165),(780,165),(810,125),(872,205),(870,300),(830,335),(780,300),(700,310),(700,332),(675,332),(675,308),(525,315),(480,308),(312,312),(312,332),(290,332),(292,318),(230,318),(208,300),(150,325),(105,295),(103,185),(165,142),(195,165),(228,145),(255,150),(190,125)],
 "estado": [(258,345),(275,322),(715,320),(733,340),(733,365),(715,384),(275,384),(258,368)],
 "entrar": [(175,455),(178,400),(235,388),(290,400),(720,400),(745,392),(815,395),(842,470),(832,535),(765,548),(740,540),(230,545),(185,530)],
 "opciones": [(207,580),(228,553),(498,553),(517,575),(517,630),(498,648),(228,648),(207,630)],
 "salir": [(530,580),(550,553),(788,553),(805,575),(805,630),(788,648),(550,648),(530,630)]}

def recorte(nombre):
    p = np.array(SILUETAS[nombre], np.int32); zona = np.zeros((H, W), np.uint8); cv2.fillPoly(zona, [p], 1)
    nucleo = cv2.erode(zona, np.ones((3, 3), np.uint8), iterations=22 if nombre == "logo" else 16)
    m = np.full((H, W), cv2.GC_BGD, np.uint8); m[zona > 0] = cv2.GC_PR_FGD; m[nucleo > 0] = cv2.GC_FGD
    x, y, w, h = cv2.boundingRect(p); r = slice(max(0, y-30), y+h+30), slice(max(0, x-40), x+w+40)
    mm = m[r].copy(); cv2.setRNGSeed(1)
    cv2.grabCut(A[r].copy(), mm, None, np.zeros((1, 65)), np.zeros((1, 65)), 6, cv2.GC_INIT_WITH_MASK)
    g = np.zeros((H, W), np.uint8); g[r] = np.where((mm == 1) | (mm == 3), 255, 0)
    if nombre == "logo":                       # cielo que queda entre las alas, la cola y las cuerdas
        b, v, ro = (A[..., i].astype(int) for i in range(3))
        cielo = ((b > v + 12) & (ro > v + 8) & (b + v + ro > 330)).astype(np.uint8)
        cielo = cv2.morphologyEx(cielo, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
        arriba = np.zeros((H, W), np.uint8); cv2.fillPoly(arriba, [np.array([(185,0),(760,0),(760,166),(640,163),(420,160),(240,156),(185,140)])], 1)
        cv2.fillPoly(arriba, [np.array([(780,120),(872,120),(872,190),(790,182)])], 1)
        g[(cv2.dilate(cielo, np.ones((3, 3), np.uint8)) & arriba) > 0] = 0
        cuerno = np.zeros((H, W), np.uint8); cv2.fillPoly(cuerno, [np.array([(555,64),(555,37),(578,35),(589,50),(589,76),(580,82)])], 1)
        g[(cuerno > 0) & (cielo == 0)] = 255
        arriba[:86, :215] = 0                            # la punta del tejado no es del logo
        g[(A.max(2) < 135) & (arriba > 0)] = 255        # puntas oscuras de alas y cuerdas
        for poli in (                                    # tablón, poste, barra, estandarte y ala de la derecha
            [(632,164),(770,167),(789,188),(789,289),(757,316),(700,308),(640,300)],
            [(760,163),(768,158),(808,137),(812,130),(820,130),(825,138),(822,146),(808,152),(800,170),(787,180),(776,167)],
            [(788,183),(808,175),(845,181),(868,200),(869,208),(862,210),(850,200),(790,190)],
            [(789,188),(865,200),(866,295),(848,311),(842,309),(827,329),(806,310),(803,299),(789,290)],
            [(632,60),(660,57),(653,66),(690,84),(718,110),(736,141),(726,133),(703,131),(684,140),(672,158),(655,149),(632,152),(597,130),(598,112),(622,103),(638,76),(628,68)]):
            cv2.fillPoly(g, [np.array(poli, np.int32)], 255)
        cv2.line(g, (815, 149), (838, 182), 255, 3)
    n, et, est, _ = cv2.connectedComponentsWithStats(g)   # fuera motas sueltas
    for i in range(1, n):
        if est[i, 4] < 60: g[et == i] = 0
    return g

alfas = {k: recorte(k) for k in SILUETAS}
alfas["cadenas"] = np.zeros((H, W), np.uint8)
# Las cadenas pertenecen a la pieza de la que cuelgan
oscuro = (A.max(2) < 165).astype(np.uint8)
for pieza, x0, y0, x1, y1 in (("logo",294,300,312,328), ("logo",679,300,697,328), ("cadenas",250,540,268,556), ("cadenas",743,540,762,556)):
    z = np.zeros((H, W), np.uint8); z[y0:y1, x0:x1] = 1; alfas[pieza][(z & oscuro) > 0] = 255

CAJAS = {"gracias": (1266, 880, 1626, 926)}
for d in ("n", "m"): shutil.rmtree(sal / d, ignore_errors=True); (sal / d).mkdir(parents=True)      # solo lo suyo: ui/ y vida/ son de otros programas
grande = lambda im, inter=cv2.INTER_LANCZOS4: cv2.resize(im, (1920, 1080), interpolation=inter)
Image.open(raiz / "arte/fondo-conexion.png").resize((2070, 1080), Image.LANCZOS).save(sal / "paisaje.jpg", quality=93, subsampling=0)
Image.fromarray(grande(B)[..., ::-1]).save(sal / "fondo.jpg", quality=93, subsampling=0)

posiciones = {}; GA = grande(A)
def caja(alfa, margen):
    ys, xs = np.where(alfa > 8)
    x0, y0, x1, y1 = xs.min()-margen, ys.min()-margen, xs.max()+1+margen, ys.max()+1+margen
    return int(x0 // 4 * 4), int(y0 // 4 * 4), int(-(-x1 // 4) * 4), int(-(-y1 // 4) * 4)
def pieza(nombre, color, alfa, margen=2):
    x0, y0, x1, y1 = posiciones[nombre] = caja(alfa, margen)
    return Image.fromarray(np.dstack([color[y0:y1, x0:x1, ::-1], alfa[y0:y1, x0:x1]]).astype(np.uint8), "RGBA")
GAl = {k: cv2.GaussianBlur(grande(a, cv2.INTER_CUBIC), (0, 0), .7) for k, a in alfas.items()}
for k in ("logo", "cadenas"): pieza(k, GA, GAl[k]).save(sal / f"{k}.png")

# Botones: al pasar el ratón crecen y se encienden. El juego reproduce la animación (tiene que llamarse .apng) una vez y se queda en el último fotograma.
CRECE, CUADROS = 1.045, 10
def boton(k, mx, my=12):
    x0, y0, x1, y1 = caja(GAl[k], 0); x0, y0, x1, y1 = x0 - mx, y0 - my, x1 + mx, y1 + my; posiciones[k] = x0, y0, x1, y1
    base = np.dstack([GA[y0:y1, x0:x1, ::-1], GAl[k][y0:y1, x0:x1]]).astype(np.float32); h, w = base.shape[:2]
    Image.fromarray(base.astype(np.uint8), "RGBA").save(sal / f"{k}.png")
    pre = base.copy(); pre[..., :3] *= base[..., 3:] / 255; cuadros = []
    for i in range(1, CUADROS + 1):
        p = i / CUADROS; t = 1 + 2.2 * (p - 1) ** 3 + 1.2 * (p - 1) ** 2      # frena al final con un rebote mínimo
        e = 1 + (CRECE - 1) * t; M = np.float32([[e, 0, w / 2 * (1 - e)], [0, e, h / 2 * (1 - e)]])
        g = np.clip(cv2.warpAffine(pre, M, (w, h), flags=cv2.INTER_CUBIC), 0, 255); al = g[..., 3] / 255; c = min(t, 1)
        rgb = np.clip(g[..., :3] * (1 + np.array([.2, .14, .05]) * c) + 5 * c * al[..., None], 0, 255)
        halo = np.clip(cv2.GaussianBlur(al, (0, 0), 5) * 1.1, 0, 1) * c * (1 - al); total = al + halo
        borde = np.minimum(np.minimum(np.arange(w), np.arange(w)[::-1])[None, :], np.minimum(np.arange(h), np.arange(h)[::-1])[:, None])
        total = np.where(al > .5, total, total * np.clip(borde / 4, 0, 1))       # el brillo se apaga antes del borde
        color = (rgb + np.array([255, 186, 70]) * halo[..., None]) / np.maximum(al + halo, 1e-3)[..., None]
        cuadros.append(Image.fromarray(np.dstack([color, total * 255]).clip(0, 255).astype(np.uint8), "RGBA"))
    cuadros[0].save(sal / f"{k}-luz.apng", format="PNG", save_all=True, append_images=cuadros[1:], duration=20, loop=1, disposal=0, blend=0)
boton("entrar", 28); boton("opciones", 16); boton("salir", 16)

# --- cartel de estado, sin el número (o entero vacío) para que el juego ponga lo real
def borrar(x0, x1):
    im = A.copy(); m = np.zeros((H, W), np.uint8); z = A[336:369, x0:x1].max(2) > 92
    m[336:369, x0:x1] = z; return cv2.inpaint(im, cv2.dilate(m, np.ones((5, 5), np.uint8)), 4, cv2.INPAINT_TELEA)
pieza("estado", grande(borrar(543, 602)), GAl["estado"]).save(sal / "estado.png")
def escribir(im, x, y, t, tam, color=CREMA):
    """Texto con el grosor de la letra de la imagen, dibujado a 4x para que quede suave."""
    g = Image.new("RGBA", (im.width * 4, im.height * 4)); d = ImageDraw.Draw(g); f = ImageFont.truetype(FUENTE, tam * 4)
    for dx, dy, c, trazo in ((4, 6, (20, 12, 10, 190), 4), (0, 0, color, 2)):
        d.text((x * 4 + dx, y * 4 + dy), t, font=f, anchor="ls", fill=c, stroke_width=trazo, stroke_fill=c)
    im.alpha_composite(g.resize(im.size, Image.LANCZOS))
BASE = round(360 * FY); TAM = 26
apagado = pieza("estado", grande(borrar(280, 700)), GAl["estado"]); ox, oy = posiciones["estado"][:2]
punto = Image.new("RGBA", (120, 120)); ImageDraw.Draw(punto).ellipse((12, 12, 107, 107), fill=(142, 146, 156, 255), outline=(40, 36, 40, 255), width=8); punto = punto.resize((26, 26), Image.LANCZOS)
f = ImageFont.truetype(FUENTE, TAM); t = "Servidor apagado"; ancho = f.getlength(t) + 44; x = (apagado.width - ancho) / 2
apagado.alpha_composite(punto, (round(x), round(352 * FY) - oy - 13)); escribir(apagado, x + 44, BASE - oy, t, TAM); apagado.save(sal / "estado-apagado.png")
# números: n/3.png pegado a la derecha y m/20.png ("/20") pegado a la izquierda
X = round(561 * FX)
def numero(t, ruta, maximo, derecha):
    g = Image.new("RGBA", (160, 40)); escribir(g, 6, 28, t, TAM); c = g.getbbox(); g = g.crop((c[0], 0, c[2], 40))
    if g.width > maximo: g = g.resize((maximo, 40), Image.LANCZOS)
    o = Image.new("RGBA", (maximo, 40)); o.alpha_composite(g, (maximo - g.width if derecha else 0, 0)); o.save(sal / ruta)
for n in range(0, 41): numero(str(n), f"n/{n}.png", 28, True)
for m in (0, 4, 5, 6, 8, 10, 12, 15, 16, 20, 24, 25, 30, 32, 40, 50, 60, 64, 80, 100): numero(f"/{m}", f"m/{m}.png", 44, False)
posiciones["n"] = (X - 22, BASE - 28, X + 6, BASE + 12); posiciones["m"] = (X, BASE - 28, X + 44, BASE + 12)

# --- textos de abajo
cristal = lambda im: ImageDraw.Draw(im).rounded_rectangle((0, 0, im.width - 1, im.height - 1), 9, fill=(16, 10, 20, 120))
x0, y0, x1, y1 = (round(c * k) // 4 * 4 for c, k in zip(CAJAS["gracias"], (FX, FY, FX, FY)))
trozo = GA[y0:y1, x0:x1]; letra = np.clip((trozo.min(2).astype(np.float32) - 120) / 90, 0, 1)
letra[:9] = letra[-9:] = 0; letra[:, :14] = letra[:, -14:] = 0      # solo letras y corazón, sin el agua del borde
gr = Image.new("RGBA", (x1 - x0, y1 - y0)); cristal(gr)
gr.alpha_composite(Image.fromarray(np.dstack([np.full_like(trozo, 1) * np.array(CREMA[:3], np.uint8), (letra * 255).astype(np.uint8)]), "RGBA")); gr.save(sal / "gracias.png")
posiciones["gracias"] = (x0, y0, x1, y1)
v = Image.new("RGBA", (220, 48)); cristal(v); escribir(v, 19, 33, f"Quesitos v{version}", 24); v.save(sal / "version.png")
posiciones["version"] = (74, 1014, 294, 1062)
# pilar de piedra que sale del agua, donde se pone el personaje del jugador: ladrillos del muro del dragón con el pie metido en el lago
AN, AL, AGUA = 212, 104, 78      # AGUA = altura a la que empieza a hundirse
muro = np.asarray(Image.fromarray(grande(B)[904:1058, 62:376, ::-1]).resize((AN, AL), Image.LANCZOS)).astype(np.float32); Y, X = np.mgrid[0:AL, 0:AN].astype(np.float32)
muro = muro * (1 - .35 * np.clip(Y / AL, 0, 1))[..., None]
moja = np.clip((Y - AGUA + 3 * np.sin(X / 9)) / (AL - AGUA), 0, 1); al = np.where(moja > 0, .55 * (1 - moja), 1.0)
onda = np.exp(-((Y - AGUA + 3 * np.sin(X / 9)) / 1.6) ** 2) * .75; muro = muro * (1 - onda[..., None]) + np.array([196, 190, 236]) * onda[..., None]
m = Image.new("L", (AN * 4, AL * 4)); ImageDraw.Draw(m).rounded_rectangle((8, 4, AN * 4 - 9, AL * 4 + 40), 22, fill=255); m = np.asarray(m.resize((AN, AL), Image.LANCZOS)) / 255
Image.fromarray(np.dstack([muro, al * m * 255]).clip(0, 255).astype(np.uint8), "RGBA").save(sal / "losa.png"); posiciones["losa"] = (1330, 914, 1330 + AN, 914 + AL)
(raiz / "arte/menu/posiciones.json").write_text(json.dumps(posiciones, indent=1), encoding="utf-8")
