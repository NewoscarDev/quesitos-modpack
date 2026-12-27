"""Dibuja los paneles del inventario y del cofre y recorta los adornos y botones de los bocetos aprobados.
Uso: python arte/interfaz/interfaz.py    (necesita opencv, numpy y pillow)
Todo va a 4 píxeles por cada unidad de la interfaz del juego. Las casillas están donde las pone Minecraft: no se pueden mover."""
import pathlib, shutil, cv2, numpy as np
from PIL import Image
AQUI = pathlib.Path(__file__).resolve().parent; RES = AQUI.parents[1] / "interfaz/src/main/resources"
MC = RES / "paquete/assets/minecraft/textures/gui"; MIO = RES / "assets/quesitos_interfaz/textures/gui"
for d in (MC / "container", MIO): d.mkdir(parents=True, exist_ok=True)
U = 4; rng = np.random.default_rng(7)
INV, COF, PAU = (np.asarray(Image.open(AQUI / f"boceto-{n}.png").convert("RGB")) for n in ("inventario", "cofre", "pausa"))
COFRE2 = np.asarray(Image.fromarray(COF).resize((1204, 1400), Image.LANCZOS))
def guardar(im, ruta):
    im = Image.fromarray(np.clip(im, 0, 255).astype(np.uint8), "RGBA") if isinstance(im, np.ndarray) else im
    im.save(ruta, optimize=True); pathlib.Path(str(ruta) + ".mcmeta").write_text('{"texture":{"blur":true,"clamp":true}}\n', encoding="utf-8")
def limpio(rgb, m):
    """Junta color y silueta; el borde toma el color de dentro para que no asome el fondo."""
    m = m.astype(np.uint8); dentro = cv2.erode(m, np.ones((3, 3), np.uint8)); fuera = ((m > 0) & (dentro == 0))
    al = cv2.GaussianBlur(m * 255.0, (0, 0), .6); al[cv2.dilate(m, np.ones((3, 3), np.uint8)) == 0] = 0
    r = rgb.astype(np.float32).copy(); r[fuera] = r[fuera] * .55; r[m == 0] = (22, 12, 8)
    return np.dstack([r, al])

# ---------- madera ----------
trozos = [PAU[604:650, 505:785], PAU[604:650, 885:1160], PAU[690:736, 500:695], PAU[690:736, 975:1165], PAU[262:306, 500:675], PAU[262:306, 990:1165]]
def madera(w, h, media):
    o = np.zeros((h + 60, w + 300, 3), np.float32); y = 0; k = 0
    while y < h:
        x = -int(rng.integers(0, 90)); alto = 38
        while x < w:
            t = trozos[rng.integers(len(trozos))].astype(np.float32); s = 4; t = t[s:s + alto]; t = t[:, ::-1] if rng.random() < .5 else t
            t = t - t.mean((0, 1)) + np.array(media) + rng.normal(0, 2.5); a = max(x, 0); b = min(x + t.shape[1], w + 300)
            o[y:y + t.shape[0], a:b] = t[:, a - x:b - x]; x += t.shape[1]
            if 0 < x < w: o[y:y + alto, x - 1:x + 1] *= .72
        o[y + alto - 2:y + alto] *= .62; o[y:y + 1] *= 1.12; y += alto
    return o[:h, :w]

# ---------- marcos y casillas ----------
ORO = [(20, 10, 5), (20, 10, 5), (150, 86, 30), (232, 164, 74), (255, 212, 124), (246, 186, 90), (232, 160, 62), (214, 138, 48), (194, 118, 40), (172, 98, 32), (146, 80, 26), (118, 62, 22), (84, 44, 16), (44, 22, 10), (20, 10, 5)]
def veta(n, fuerza): return cv2.GaussianBlur(rng.normal(0, 1, (1, n)).astype(np.float32), (0, 0), 5)[0] * fuerza * 3
def marco(im, x, y, w, h, colores, corte=0):
    """Marco hacia dentro, con luz arriba e izquierda. corte = esquinas en chaflán."""
    H, W = im.shape[:2]; yy, xx = np.mgrid[0:H, 0:W]; d = np.minimum.reduce([xx - x, x + w - 1 - xx, yy - y, y + h - 1 - yy]).astype(np.float32)
    esq = np.minimum(xx - x, x + w - 1 - xx) + np.minimum(yy - y, y + h - 1 - yy); d = np.minimum(d, (esq - corte) / 1.0) if corte else d
    abajo = (y + h - 1 - yy <= d + .5) | (x + w - 1 - xx <= d + .5)
    grano = veta(W, 9)[None, :] * (np.minimum(yy - y, y + h - 1 - yy) < np.minimum(xx - x, x + w - 1 - xx)) + veta(H, 9)[:, None] * (np.minimum(yy - y, y + h - 1 - yy) >= np.minimum(xx - x, x + w - 1 - xx))
    for i, c in enumerate(colores):
        z = (d >= i) & (d < i + 1); im[z, :3] = np.array(c, np.float32) + (grano[z][:, None] if sum(c) > 200 else 0); im[z & abajo, :3] *= .84
    if im.shape[2] == 4: im[(d < 0) & (xx >= x) & (xx < x + w) & (yy >= y) & (yy < y + h), 3] = 0
TIRA = [(28, 14, 7), (222, 158, 82), (198, 132, 62), (160, 98, 42), (104, 60, 26), (28, 14, 7)]
HUESO = [(28, 14, 7), (244, 212, 154), (220, 178, 116), (184, 138, 84), (122, 82, 46), (28, 14, 7)]
def casillas(im, x, y, cols, filas, fondo=(62, 46, 36), linea=TIRA):
    """Grupo de casillas de 18 x 18 unidades; x, y en unidades."""
    x, y, w, h = x * U, y * U, cols * 18 * U, filas * 18 * U; t = madera(w, h, fondo); im[y:y + h, x:x + w, :3] = np.array(fondo) + (t - np.array(fondo)) * .35
    for c in range(cols):
        for f in range(filas):
            a, b = x + c * 72, y + f * 72
            for i, k in enumerate((.5, .66, .82, .92)):
                im[b + 4 + i, a + 4 + i:a + 68, :3] *= k; im[b + 4 + i:b + 68, a + 4 + i, :3] *= k
    n = len(linea)
    for c in range(1, cols):
        for i, col in enumerate(linea): im[y:y + h, x + c * 72 - n // 2 + i, :3] = col
    for f in range(1, filas):
        for i, col in enumerate(linea): im[y + f * 72 - n // 2 + i, x:x + w, :3] = col
    marco(im, x - 2, y - 2, w + 4, h + 4, linea)
def nudos(im, w, h):
    """Anillas en el marco, a tercios de cada lado."""
    for f in (.3, .62):
        for q in (im[:16, int(w * U * f):][:, :14], im[h * U - 16:h * U, int(w * U * (1 - f)):][:, :14]): anilla(q)
        for q in (im[int(h * U * f):, :16][:14], im[int(h * U * (1 - f)):, w * U - 16:w * U][:14]): anilla(q.transpose(1, 0, 2))
def anilla(q):
    for i, k in enumerate((.35, .62, 1.12, 1.25, 1.16, 1.05, .98, .92, .86, .8, .7, .55, .35, .8)): q[2:14, i, :3] = np.clip(q[2:14, i, :3] * k, 0, 255)
def remache(im, cx, cy, r=5):
    cv2.circle(im, (cx, cy), r + 1, (30, 15, 8, 255), -1, cv2.LINE_AA); cv2.circle(im, (cx, cy), r - 1, (214, 146, 56, 255), -1, cv2.LINE_AA); cv2.circle(im, (cx - 1, cy - 1), max(r - 4, 1), (255, 222, 150, 255), -1, cv2.LINE_AA)
def panel(w, h, media=(112, 68, 36)):
    im = np.zeros((h * U, w * U, 4), np.float32); im[..., 3] = 255; im[..., :3] = madera(w * U, h * U, media); marco(im, 0, 0, w * U, h * U, ORO, 12); w > 100 and nudos(im, w, h); return im
def lienzo(im):
    o = np.zeros((1024, 1024, 4), np.float32); o[:im.shape[0], :im.shape[1]] = im; return o
def barra(im, y, x0=4, x1=172):
    for i, c in enumerate([(34, 18, 9), (232, 170, 84), (196, 126, 48), (140, 80, 28), (34, 18, 9)]): im[y + i, x0 * U:x1 * U, :3] = np.array(c) + (veta((x1 - x0) * U, 8)[:, None] if i in (1, 2, 3) else 0)

p = panel(176, 166)
casillas(p, 7, 7, 1, 4, (86, 72, 60), HUESO)
p[7 * U:79 * U, 25 * U:76 * U, :3] = (6, 4, 6); marco(p, 25 * U, 7 * U, 51 * U, 72 * U, [(20, 10, 5), (240, 176, 84), (214, 140, 52), (170, 98, 34), (104, 56, 20), (20, 10, 5)])
for cx, cy in ((27, 9), (74, 9), (27, 77), (74, 77)): remache(p, cx * U, cy * U, 7)
claro = HUESO
casillas(p, 97, 17, 2, 2, (84, 66, 52), claro); casillas(p, 153, 27, 1, 1, (84, 66, 52), claro); casillas(p, 76, 61, 1, 1, (84, 66, 52), claro)
barra(p, 80 * U + 1); casillas(p, 7, 83, 9, 3); casillas(p, 7, 141, 9, 1)
z = INV[236:292, 1052:1112]; z = cv2.resize(z, None, fx=.94, fy=.94, interpolation=cv2.INTER_AREA); hsv = cv2.cvtColor(z, cv2.COLOR_RGB2HSV)
m = ((hsv[..., 2] > 195) & (hsv[..., 1] > 110)).astype(np.uint8); n, et, est, _ = cv2.connectedComponentsWithStats(m); m = (et == 1 + est[1:, 4].argmax()).astype(np.uint8)
fl = limpio(z, cv2.dilate(m, np.ones((3, 3), np.uint8))); ys, xs = np.where(fl[..., 3] > 8); fl = fl[ys.min():ys.max() + 1, xs.min():xs.max() + 1]; y0 = round(35.5 * U - fl.shape[0] / 2); x0 = round(143 * U - fl.shape[1] / 2)
a = fl[..., 3:] / 255; q = p[y0:y0 + fl.shape[0], x0:x0 + fl.shape[1]]; q[..., :3] = q[..., :3] * (1 - a) + fl[..., :3] * a
o = lienzo(p); vieja = AQUI / "vanilla-efectos.png"           # los recuadros de los efectos van en la misma imagen: los conserva
e = Image.fromarray(madera(120 * U, 32 * U, (84, 52, 30)).clip(0, 255).astype(np.uint8)).convert("RGBA"); e = np.asarray(e).astype(np.float32).copy(); marco(e, 0, 0, 480, 128, ORO[:8], 6); o[166 * U:198 * U, :480] = e
e = e[:, :128].copy(); e[..., 3] = 255; e[..., :3] = madera(128, 128, (84, 52, 30)); marco(e, 0, 0, 128, 128, ORO[:8], 6); o[198 * U:230 * U, :128] = e
for k, luz in ((0, 1), (1, 1.35)):                            # ranuras de la pantalla de efectos y de la lista (24 x 24)
    e = np.zeros((96, 96, 4), np.float32); e[..., 3] = 255; e[..., :3] = madera(96, 96, (84, 52, 30)) * luz; marco(e, 0, 0, 96, 96, ORO[:8], 6); o[166 * U:190 * U, (141 + 24 * k) * U:(165 + 24 * k) * U] = e
guardar(o, MC / "container/inventory.png")

c = panel(176, 222, (104, 62, 33)); casillas(c, 7, 17, 9, 6, (58, 38, 27)); casillas(c, 7, 139, 9, 3, (58, 38, 27)); casillas(c, 7, 197, 9, 1, (58, 38, 27))
barra(c, 126 * U + 2); guardar(lienzo(c), MC / "container/generic_54.png")

# ---------- adornos ----------
lista = []
def adorno(pantalla, nombre, im, x, y, escala):
    """x, y en unidades desde la esquina del panel. escala = píxeles del boceto por unidad."""
    ys, xs = np.where(im[..., 3] > 8); y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1; im = im[y0:y1, x0:x1]
    guardar(np.pad(im, ((2, 2), (2, 2), (0, 0))), MIO / f"{nombre}.png")
    lista.append(f"{pantalla} {nombre} {x + (x0 - 2) / escala:.2f} {y + (y0 - 2) / escala:.2f} {(x1 - x0 + 4) / escala:.2f} {(y1 - y0 + 4) / escala:.2f} {x1 - x0 + 4} {y1 - y0 + 4}")
def hojas(src, x0, y0, x1, y1, fuera=()):
    z = src[y0:y1, x0:x1]; r, g, b = (z[..., i].astype(int) for i in range(3)); v = ((g > r * 1.02) & (g > b * 1.35) & (g > 48)).astype(np.uint8)
    claro_ = ((g > 150) & (g > b * 1.5) & (r < g * 1.25)).astype(np.uint8); v = cv2.morphologyEx(v | (claro_ & cv2.dilate(v, np.ones((9, 9), np.uint8))), cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8))
    for (a, b_, c_, d) in fuera: v[b_ - y0:d - y0, a - x0:c_ - x0] = 0
    n, et, est, _ = cv2.connectedComponentsWithStats(v); v = np.isin(et, [i for i in range(1, n) if est[i, 4] > 40]).astype(np.uint8)
    return limpio(z, cv2.dilate(v, np.ones((5, 5), np.uint8)))
def silueta(src, *poligonos, holgura=5):
    m = np.zeros(src.shape[:2], np.uint8)
    for q in poligonos: cv2.fillPoly(m, [np.int32(q)], 1)
    g = np.where(cv2.dilate(m, np.ones((holgura, holgura), np.uint8)) > 0, cv2.GC_PR_FGD, cv2.GC_BGD).astype(np.uint8); g[cv2.erode(m, np.ones((17, 17), np.uint8)) > 0] = cv2.GC_FGD
    ys, xs = np.where(m); a, b, c_, d = max(ys.min() - 30, 0), ys.max() + 30, max(xs.min() - 30, 0), xs.max() + 30; z = src[a:b, c_:d]; gg = g[a:b, c_:d].copy(); zi = z.astype(int); dentro = m[a:b, c_:d] > 0
    gg[dentro & (zi[..., 0] > 170) & (zi[..., 1] > 120) & (zi[..., 1] > zi[..., 2] * 1.12)] = cv2.GC_FGD; cielo = (zi[..., 2] > 105) & (zi[..., 2] > zi[..., 0] * 1.08); gg[cielo] = cv2.GC_BGD
    cv2.grabCut(z[..., ::-1].copy(), gg, None, np.zeros((1, 65)), np.zeros((1, 65)), 6, cv2.GC_INIT_WITH_MASK); f = (np.isin(gg, (1, 3)) & ~cielo).astype(np.uint8); f = cv2.morphologyEx(f, cv2.MORPH_CLOSE, np.ones((3, 3), np.uint8))
    n, et, est, _ = cv2.connectedComponentsWithStats(f); return limpio(z, np.isin(et, [i for i in range(1, n) if est[i, 4] > 150])), c_, a
i1 = lambda pts: [(x / 2 + 420, y / 2) for x, y in pts]
EI = 4.3; PX, PY = 465, 103
def inv(nombre, im, x0, y0, dx=0, dy=0): adorno("inventario", nombre, im, (x0 - PX) / EI + dx, (y0 - PY) / EI + dy, EI)
dr, x0, y0 = silueta(INV, i1([(750,187),(800,112),(900,52),(1000,28),(1056,45),(1042,62),(1075,110),(1140,178),(1182,168),(1162,85),(1212,92),(1214,45),(1255,38),(1300,60),(1370,70),(1400,50),(1430,65),(1434,100),(1452,84),(1500,80),(1580,108),(1690,178),(1755,276),(1690,248),(1600,246),(1560,254),(1530,222),(1470,212),(1455,230),(1270,232),(1235,250),(1180,255),(1140,225),(1068,212),(1058,250),(992,250),(985,205),(870,212)]))
inv("dragon-inventario", dr, x0, y0, 0, -2)
inv("hojas-arriba-izq", hojas(INV, 428, 85, 548, 226, [(512, 160, 548, 226)]), 428, 85); inv("hojas-arriba-der", hojas(INV, 1132, 104, 1240, 262), 1132, 104)
inv("flor-der", hojas(INV, 1172, 438, 1238, 500), 1172, 438, -.5, -4); inv("nudo-izq", hojas(INV, 456, 440, 526, 500), 456, 440, 0, -4)
inv("hojas-abajo-izq", hojas(INV, 455, 735, 560, 818), 455, 735, 0, 1); inv("hojas-abajo-der", hojas(INV, 1160, 742, 1238, 802), 1160, 742, 0, 1)

dc, x0, y0 = silueta(COFRE2, [(492,87),(560,42),(720,4),(742,15),(738,45),(778,98),(790,50),(798,0),(832,0),(845,25),(880,12),(900,20),(925,0),(946,5),(930,50),(948,75),(940,112),(905,152),(800,152),(772,130),(738,122),(733,158),(690,158),(660,148),(655,112),(600,92)], [(912,112),(985,100),(990,60),(970,25),(985,12),(1100,35),(1150,58),(1203,97),(1203,103),(1120,102),(1050,116),(990,118),(985,158),(930,158),(912,135)])
adorno("cofre", "dragon-cofre", dc, 70 + (x0 - 492) / 6.08, -23.5 + y0 / 6.08, 6.08)
for n, x0, y0, x1, y1 in (("hojas-medio-izq", 14, 790, 134, 985), ("hojas-medio-der", 1095, 815, 1200, 985)):
    adorno("cofre-abajo", n, hojas(COFRE2, x0, y0, x1, y1), (x0 - 80) / 6.4 + (173 - 1060 / 6.4 if "der" in n else 0), 72 + (y0 - 852) / 6.4, 6.4)
for n in ("hojas-arriba-izq", "hojas-arriba-der"): lista.append(next(l for l in lista if f" {n} " in l).replace("inventario ", "cofre ", 1))
for n in ("hojas-abajo-izq", "hojas-abajo-der"): lista.append(next(l for l in lista if f" {n} " in l).replace("inventario ", "cofre-abajo ", 1))

# ---------- menú del juego: botones de 80 píxeles de alto ----------
def tablon(nombre, x0, y0, x1, cap, medio, alto=82, esq=13):
    izq, der = PAU[y0:y0 + alto, x0:x0 + cap], PAU[y0:y0 + alto, x1 - cap:x1]; mm = np.concatenate([PAU[y0b:y0b + alto, a:b] for y0b, a, b in medio], 1); mm = np.concatenate([mm, mm[:, ::-1]], 1)
    while mm.shape[1] < 800: mm = np.concatenate([mm, mm], 1)
    mm = mm.copy(); mm[-6:] = (30, 14, 7)      # sin las hojas que asoman por debajo
    t = np.concatenate([izq, mm[:, :800], der], 1).astype(np.float32); t = np.dstack([t, np.full(t.shape[:2], 255.0)]); H, W = t.shape[:2]; yy, xx = np.mgrid[0:H, 0:W]
    e = np.minimum(xx, W - 1 - xx) + np.minimum(yy, H - 1 - yy); t[..., 3] = np.clip((e - esq + 1) * 128, 0, 255); borde = (np.minimum(np.minimum(xx, W - 1 - xx), np.minimum(yy, H - 1 - yy)) < 3) | (e < esq + 4); t[borde, :3] = (30, 14, 7)
    t = cv2.resize(t, (W, 80), interpolation=cv2.INTER_AREA); guardar(t, MIO / f"{nombre}.png"); lista.append(f"medida {nombre} 0 0 {W / 4} 20 {W} 80")
tablon("boton", 460, 416, 832, 36, [(589, 505, 785), (589, 885, 1160)])
tablon("placa", 667, 130, 1005, 30, [(130, 690, 699)], 76, 16)
def suelto(nombre, im, w=None):
    ys, xs = np.where(im[..., 3] > 8); im = im[ys.min():ys.max() + 1, xs.min():xs.max() + 1]; im = np.pad(im, ((2, 2), (2, 2), (0, 0))); guardar(im, MIO / f"{nombre}.png"); lista.append(f"medida {nombre} 0 0 {im.shape[1] / 4:.2f} {im.shape[0] / 4:.2f} {im.shape[1]} {im.shape[0]}"); return im
z = PAU[42:100, 533:655]; q = z.astype(int); v = (q[..., 0] > q[..., 2] + 12).astype(np.uint8); n, et, est, _ = cv2.connectedComponentsWithStats(v, connectivity=8); d = suelto("punta", limpio(z, cv2.dilate((et == 1 + est[1:, 4].argmax()).astype(np.uint8), np.ones((3, 3), np.uint8))))
b = PAU[413:501, 356:450].astype(np.float32); b = np.dstack([b, np.full(b.shape[:2], 255.0)]); yy, xx = np.mgrid[0:88, 0:94]; e = np.minimum(xx, 93 - xx) + np.minimum(yy, 87 - yy); b[..., 3] = np.clip((e - 9) * 128, 0, 255); suelto("cara", b)
suelto("enredadera-a", hojas(PAU, 434, 212, 545, 318)); suelto("enredadera-b", hojas(PAU, 1118, 222, 1232, 292)); suelto("enredadera-c", hojas(PAU, 436, 574, 540, 674)); suelto("enredadera-d", hojas(PAU, 1140, 598, 1238, 680)); suelto("enredadera-e", hojas(PAU, 1145, 355, 1222, 413))

# ---------- botones pequeños que ya son una imagen en el juego o en otros mods ----------
def recuadro(src, x0, y0, x1, y1, w, h, esq):
    t = np.asarray(Image.fromarray(src[y0:y1, x0:x1]).resize((w * U, h * U), Image.LANCZOS)).astype(np.float32); H, W = t.shape[:2]; yy, xx = np.mgrid[0:H, 0:W]; e = np.minimum(xx, W - 1 - xx) + np.minimum(yy, H - 1 - yy); return np.dstack([t, np.clip((e - esq + 1) * 128, 0, 255)])
luz = lambda t: np.dstack([np.clip(t[..., :3] * (1.25, 1.2, 1.1) + 14, 0, 255), t[..., 3]])
r = recuadro(INV, 922, 362, 1021, 452, 20, 18, 12); o = np.zeros((1024, 1024, 4), np.float32); o[:72, :80] = r; o[19 * U:37 * U, :80] = luz(r); guardar(o, MC / "recipe_button.png")
suelto("papelera", recuadro(INV, 1121, 800, 1234, 903, 28, 26, 14)); suelto("escudo", recuadro(INV, 1114, 357, 1207, 447, 20, 18, 10))
f = recuadro(COFRE2, 1030, 114, 1126, 204, 12, 12, 5); suelto("ordenar", f)

# ---------- pantallas de otros mods que van pegadas al inventario: dibujadas de cero con las medidas que ellos esperan ----------
def destino(mod, nombre): d = RES / f"paquete/assets/{mod}/textures/gui"; d.mkdir(parents=True, exist_ok=True); return d / nombre
def pega(o, im, x, y): o[int(y * U):int(y * U) + im.shape[0], int(x * U):int(x * U) + im.shape[1]] = im
def gema(w, h, color, aro=(206, 132, 46)):
    m = np.zeros((h * U, w * U, 4), np.uint8); c = (w * 2, h * 2); r = min(w, h) * 2 - 2
    for q, k in ((r, (24, 12, 6)), (r - 3, aro), (r - 8, (24, 12, 6)), (r - 10, color)):
        if q > 0: cv2.circle(m, c, q, (*k, 255), -1, cv2.LINE_AA)
    cv2.circle(m, (c[0] - r // 4, c[1] - r // 4), max(r // 6, 1), (255, 245, 215, 255), -1, cv2.LINE_AA); return m.astype(np.float32)
# Curios: columna de huecos (con y sin los de apariencia), barra para desplazarse e iconos
o = np.zeros((1024, 1024, 4), np.float32)
def columna(w, cx, barra_=False):
    q = panel(w + 4, 158); casillas(q, cx, 7, 1, 8)            # sobra un poco a la derecha: el borde lo tapa el inventario
    if barra_: q[7 * U:151 * U, cx * U:(cx + 14) * U, :3] = (40, 27, 19); marco(q, cx * U, 7 * U, 14 * U, 144 * U, TIRA)
    return q[:, :w * U]
pega(o, columna(27, 7), 0, 0); pega(o, columna(22, 7, True), 27, 0); pega(o, columna(45, 26), 92, 0)
s = np.zeros((72, 72, 4), np.float32); s[..., 3] = 255; casillas(s, 0, 0, 1, 1); pega(o, s, 138, 0)
for x, y, l, col in ((52, 2, 10, (214, 205, 190)), (52, 16, 10, (255, 206, 90)), (65, 1, 8, (214, 205, 190)), (65, 11, 8, (255, 206, 90)), (76, 1, 6, (236, 220, 184)), (84, 1, 6, (84, 56, 36))): pega(o, gema(l, l, col), x, y)
guardar(o, destino("curios", "inventory.png"))
# La pantalla de Curios de ahora ("revamp"): fondo aparte y huecos aparte
o = np.zeros((1024, 1024, 4), np.float32); pega(o, columna(31, 7), 0, 0); pega(o, panel(32, 166), 91, 0)
q = panel(28, 24); pega(o, q, 32, 0)
def flecha(izq, tono, luz=1):
    q = np.zeros((12 * U, 11 * U, 4), np.float32); q[..., 3] = 255; q[..., :3] = madera(44, 48, (104, 62, 33)) * luz; marco(q, 0, 0, 44, 48, TIRA); z = q.astype(np.uint8).copy()
    cv2.fillPoly(z, [np.int32([(30, 12), (12, 24), (30, 36)] if izq else [(14, 12), (32, 24), (14, 36)])], (*tono, 255), cv2.LINE_AA); return z.astype(np.float32)
for x, y, tono, k in ((32, 25, (255, 206, 90), 1), (54, 25, (255, 232, 160), 1.35), (32, 37, (110, 80, 56), .6)): pega(o, flecha(True, tono, k), x, y); pega(o, flecha(False, tono, k), x + 11, y)
o[50 * U:68 * U, 32 * U:50 * U] = (255, 196, 80, 46)
for x, y, l, col in ((76, 1, 6, (236, 220, 184)), (84, 1, 6, (84, 56, 36))): pega(o, gema(l, l, col), x, y)
for i, tono in enumerate(((190, 180, 170), (240, 150, 60))):
    for j, k in enumerate((1, 1.35)):
        q = np.zeros((17 * U, 20 * U, 4), np.float32); q[..., 3] = 255; q[..., :3] = madera(80, 68, (104, 62, 33)) * k; marco(q, 0, 0, 80, 68, TIRA); z = np.clip(q, 0, 255).astype(np.uint8).copy()
        for g, col in ((5, (24, 12, 6)), (0, tono)): cv2.fillPoly(z, [np.int32([(18 - g, 18 - g), (40, 32), (18 - g, 50 + g)]), np.int32([(62 + g, 18 - g), (40, 32), (62 + g, 50 + g)])], (*col, 255), cv2.LINE_AA); cv2.circle(z, (40, 34), 6 + g // 2, (*col, 255), -1, cv2.LINE_AA)
        pega(o, z.astype(np.float32), 123 + 20 * i, 17 * j)
guardar(o, destino("curios", "inventory_revamp.png"))
# Armadura cosmética: el mismo inventario con cuatro casillas más y sus dos botones
c2 = panel(176, 166); c2[:] = p; casillas(c2, 97, 61, 4, 1, (84, 66, 52), claro); o = lienzo(c2)
CAM = ["..XX..XX..", ".XooXXooX.", "XooooooooX", "XooooooooX", ".XXooooXX.", "..XooooX..", "..XooooX..", "..XooooX..", "..XXXXXX..", ".........."]
for k, tono in enumerate(((236, 220, 184), (244, 176, 60))):
    q = np.zeros((40, 40, 4), np.float32)
    for y, l in enumerate(CAM):
        for x, ch in enumerate(l):
            if ch != ".": q[y * 4:y * 4 + 4, x * 4:x * 4 + 4] = (*((24, 12, 6) if ch == "X" else tuple(v * (1.05 - y * .05) for v in tono)), 255)
    pega(o, q, 10 * k, 166)
for k, tono in enumerate(((58, 40, 28), (244, 196, 92))):
    q = np.zeros((20, 20, 4), np.float32); q[...] = (24, 12, 6, 255); q[4:16, 4:16, :3] = tono; pega(o, q, 5 * k, 176)
guardar(o, destino("cosmeticarmorreworked", "cosarmorinventory.png"))
# Papelera: cuatro formas pegadas al panel y una suelta; a la derecha, las mismas en rojo (borrado inmediato)
cubo = np.asarray(Image.fromarray(INV[806:898, 1127:1229]).crop((20, 10, 82, 84)).resize((15 * U, 17 * U), Image.LANCZOS)).astype(np.float32)
o = np.zeros((1024, 1024, 4), np.float32)
for k in (0, 1):
    for x, y, w, h, cx, cy, quita in ((0, 0, 32, 25, 7, 2, "arriba"), (32, 0, 32, 25, 7, 5, "abajo"), (0, 25, 25, 31, 2, 6, "izq"), (25, 25, 25, 31, 5, 6, "der"), (0, 56, 28, 28, 5, 5, "")):
        s = 6; q = panel(w + s * (quita in ("izq", "der")), h + s * (quita in ("arriba", "abajo")))
        if quita == "arriba": q = q[s * U:]
        if quita == "abajo": q = q[:h * U]
        if quita == "izq": q = q[:, s * U:]
        if quita == "der": q = q[:, :w * U]
        q = q.copy(); casillas(q, cx, cy, 1, 1, (120, 74, 40)); a, b = cy * U + 2, cx * U + 6; z = q[a:a + 68, b:b + 60, :3]; g = cubo.mean(2, keepdims=True); es = (cubo.max(2, keepdims=True) - cubo.min(2, keepdims=True) < 34); z[:] = np.where(es, z * .08 + cubo * .92, z)
        if k: q[cy * U + 4:(cy + 18) * U - 4, cx * U + 4:(cx + 18) * U - 4, :3] = q[cy * U + 4:(cy + 18) * U - 4, cx * U + 4:(cx + 18) * U - 4, :3] * (.95, .42, .36) + (60, 6, 4)
        pega(o, q, x + 64 * k, y)
guardar(o, destino("trashslot", "slot.png"))

# ---------- mesa de trabajo, hornos, libro de recetas, cortapiedras, piedra de afilar y mesa de cartografía ----------
MESA, HORNO, LIBRO = (np.asarray(Image.open(AQUI / f"boceto-{n}.webp").convert("RGB")) for n in ("mesa", "horno", "recetas"))
DORADO = [(28, 14, 7), (252, 190, 88), (230, 150, 48), (184, 108, 32), (112, 64, 22), (28, 14, 7)]
HUECO = (56, 40, 30); PANEL = (104, 62, 33)
def banco():
    q = panel(176, 166, PANEL); barra(q, 80 * U + 1); casillas(q, 7, 83, 9, 3, HUECO, DORADO); casillas(q, 7, 141, 9, 1, HUECO, DORADO); return q
def hueco(q, x, y, lado=18):
    """Casilla suelta; las de 26 llevan el hueco de 18 centrado, como en el juego."""
    a, b, n = x * U, y * U, lado * U; q[b:b + n, a:a + n, :3] = np.array(HUECO) + (madera(n, n, HUECO) - np.array(HUECO)) * .35
    for i, k in enumerate((.5, .66, .82, .92)): q[b + 4 + i, a + 4 + i:a + n - 4, :3] *= k; q[b + 4 + i:b + n - 4, a + 4 + i, :3] *= k
    marco(q, a - 3, b - 3, n + 6, n + 6, DORADO[:3] + [DORADO[2]] + DORADO[3:], 4)
def forma(q, pts, tono, borde=(24, 12, 6), grueso=5):
    """Polígono con contorno y luz de arriba abajo; pts en unidades."""
    p_ = np.int32([[round(x * U), round(y * U)] for x, y in pts]); H, W = q.shape[:2]
    m = np.zeros((H, W), np.uint8); cv2.fillPoly(m, [p_], 255); f = cv2.dilate(m, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (grueso, grueso)))
    y0, y1 = p_[:, 1].min(), max(p_[:, 1].max(), p_[:, 1].min() + 1); luz_ = np.clip(1.16 - .42 * (np.arange(H) - y0) / (y1 - y0), .7, 1.2)[:, None, None]
    q[f > 0, :3] = borde
    if q.shape[2] == 4: q[f > 0, 3] = 255
    c = np.ones((H, W, 3)) * np.array(tono) * luz_; q[m > 0, :3] = np.clip(c, 0, 255)[m > 0]
def flecha_(q, x, y, tono=(240, 164, 56)): forma(q, [(x + 1, y + 6), (x + 13, y + 6), (x + 13, y + 1.2), (x + 22, y + 8.5), (x + 13, y + 15.8), (x + 13, y + 11), (x + 1, y + 11)], tono)
def mas(q, x, y, r=5): a = 1.2; forma(q, [(x - a, y - r), (x + a, y - r), (x + a, y - a), (x + r, y - a), (x + r, y + a), (x + a, y + a), (x + a, y + r), (x - a, y + r), (x - a, y + a), (x - r, y + a), (x - r, y - a), (x - a, y - a)], (240, 164, 56))
def equis(q, x, y, r):
    for a, b in ((-1, 1), (1, 1)): cv2.line(z_ := q[..., :3].astype(np.uint8).copy(), (int((x - r * a) * U), int((y - r) * U)), (int((x + r * a) * U), int((y + r) * U)), (30, 8, 6), 13, cv2.LINE_AA); q[..., :3] = z_
    for a, b in ((-1, 1), (1, 1)): cv2.line(z_ := q[..., :3].astype(np.uint8).copy(), (int((x - r * a) * U), int((y - r) * U)), (int((x + r * a) * U), int((y + r) * U)), (226, 52, 40), 7, cv2.LINE_AA); q[..., :3] = z_

q = banco(); casillas(q, 29, 16, 3, 3, HUECO, DORADO); hueco(q, 119, 30, 26); flecha_(q, 90, 34); guardar(lienzo(q), MC / "container/crafting_table.png")

q = banco(); hueco(q, 55, 16); hueco(q, 55, 52); hueco(q, 111, 30, 26); flecha_(q, 79, 34, (196, 124, 40))
z = HORNO[352:430, 508:598]; v = z.astype(int); m = ((v.max(2) - v.min(2) < 26) & (v.min(2) > 95)).astype(np.uint8); ys, xs = np.where(m); m = m[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
m = (cv2.resize(m * 255, (52, 50), interpolation=cv2.INTER_AREA) > 120).astype(np.uint8); fuego = np.zeros((56, 56), np.uint8); fuego[3:53, 2:54] = m; contorno = cv2.dilate(fuego, np.ones((3, 3), np.uint8))
def llama(fondo_, colores):
    f = fondo_.copy(); f[contorno > 0, :3] = (24, 12, 6); f[contorno > 0, 3] = 255
    g_ = np.linspace(0, 1, 56)[:, None, None]; c = np.array(colores[0]) * (1 - g_) + np.array(colores[1]) * g_; f[fuego > 0, :3] = np.broadcast_to(c, (56, 56, 3))[fuego > 0]; return f
q[36 * U:50 * U, 56 * U:70 * U] = llama(q[36 * U:50 * U, 56 * U:70 * U], ((176, 168, 160), (128, 120, 114)))
o = lienzo(q); pega(o, llama(np.zeros((56, 56, 4), np.float32), ((255, 226, 96), (240, 84, 20))), 176, 0)
t = np.zeros((17 * U, 24 * U, 4), np.float32); flecha_(t, 0, 0, (255, 240, 170)); pega(o, t, 176, 14)
for n in ("furnace", "blast_furnace", "smoker"): guardar(o, MC / f"container/{n}.png")

def piedra(w, h, tono=(122, 120, 116)):
    t = np.ones((h, w, 3), np.float32) * tono + cv2.resize(rng.normal(0, 9, (h // 4 + 1, w // 4 + 1)).astype(np.float32), (w, h), interpolation=cv2.INTER_NEAREST)[..., None]
    for k, y in enumerate(range(0, h, 24)): t[y:y + 2] *= .6; t[y + 2:y + 4] *= 1.12; a = 14 + 18 * (k % 2); t[y:y + 24, a:a + 2] *= .6
    return t
q = banco(); hueco(q, 19, 32); hueco(q, 138, 28, 26)
t = np.ones((57 * U, 67 * U, 3), np.float32) * (50, 47, 40) + cv2.resize(rng.normal(0, 3, (57, 67)).astype(np.float32), (67 * U, 57 * U), interpolation=cv2.INTER_NEAREST)[..., None]
q[13 * U:70 * U, 51 * U:118 * U, :3] = t; marco(q, 51 * U - 2, 13 * U - 2, 67 * U + 4, 57 * U + 4, DORADO)
q[13 * U:70 * U, 118 * U:132 * U, :3] = piedra(14 * U, 57 * U) * .62; marco(q, 118 * U, 13 * U - 2, 14 * U, 57 * U + 4, DORADO[:1] + DORADO[2:4] + DORADO[5:])
o = lienzo(q)
for k, luz_ in ((0, 1.25), (1, .8)):                          # tirador: activo y sin nada que desplazar
    t = np.dstack([piedra(48, 60, (150, 148, 144)) * luz_, np.full((60, 48), 255.0)]).astype(np.float32); marco(t, 0, 0, 48, 60, [(24, 12, 6), (226, 222, 212) if k == 0 else (130, 126, 120), (150, 146, 140)] if k == 0 else [(24, 12, 6), (130, 126, 120)])
    for y in range(18, 46, 7): t[y:y + 3, 12:36, :3] = (52, 48, 44)
    pega(o, t, 176 + 12 * k, 0)
for k, (tono, borde_) in enumerate((((92, 60, 36), DORADO[3]), ((52, 36, 26), (255, 214, 120)), ((132, 88, 50), (255, 196, 92)))):   # normal, elegida y con el ratón encima
    t = np.dstack([madera(64, 72, tono), np.full((72, 64), 255.0)]).astype(np.float32); marco(t, 0, 0, 64, 72, [(28, 14, 7), borde_, tuple(v * .75 for v in borde_), (28, 14, 7)]); pega(o, t, 0, 166 + 18 * k)
guardar(o, MC / "container/stonecutter.png")

def tachada(q, x, y):
    """Trozo de panel con la flecha tachada, para ponerlo encima cuando la mezcla no vale."""
    t = q[y * U:(y + 21) * U, x * U:(x + 28) * U].copy(); equis(t, 14, 10.5, 6); return t
q = banco(); hueco(q, 48, 18); hueco(q, 48, 39); flecha_(q, 94, 33); hueco(q, 124, 29, 26)
o = lienzo(q); pega(o, tachada(q, 92, 31), 176, 0); guardar(o, MC / "container/grindstone.png")

def pergamino(w, h):
    t = np.ones((h, w, 3), np.float32) * (222, 190, 136) + cv2.resize(rng.normal(0, 5, (h, w)).astype(np.float32), None, fx=1, fy=1)[..., None]
    a = np.ones((h, w), np.uint8)
    for lado in range(4):
        n = w if lado < 2 else h; i = 0
        while i < n:
            l = int(rng.integers(1, 5)); f = int(rng.choice([0, 0, 1, 1, 2]))
            if f: a[(slice(0, f), slice(i, i + l)) if lado == 0 else (slice(h - f, h), slice(i, i + l)) if lado == 1 else (slice(i, i + l), slice(0, f)) if lado == 2 else (slice(i, i + l), slice(w - f, w))] = 0
            i += l
    d = cv2.distanceTransform(np.pad(a, 1), cv2.DIST_L1, 3)[1:-1, 1:-1]; t[d <= 1] = (92, 58, 30); t[(d > 1) & (d <= 2)] *= .8
    return cv2.resize(np.dstack([t, a * 255.0]).astype(np.float32), (w * U, h * U), interpolation=cv2.INTER_NEAREST)
q = banco(); hueco(q, 14, 14); hueco(q, 14, 51); mas(q, 23, 41.5); flecha_(q, 37, 33); hueco(q, 140, 34, 26); o = lienzo(q)
pega(o, tachada(q, 35, 31), 226, 132); hoja_ = pergamino(66, 66); pega(o, hoja_, 176, 0)
t = hoja_.copy()
for i in range(5, 60, 4):
    for a, b in ((slice(i, i + 2), 5), (slice(i, i + 2), 60), (5, slice(i, i + 2)), (60, slice(i, i + 2))):
        a, b = (s if isinstance(s, slice) else slice(s, s + 1) for s in (a, b)); t[a.start * U:a.stop * U, b.start * U:b.stop * U, :3] = (92, 58, 30)
marco(t, 17 * U, 17 * U, 31 * U, 31 * U, [(92, 58, 30)] * U); pega(o, t, 176, 66)
pega(o, pergamino(50, 50), 176, 132)
t = np.zeros((66 * U, 66 * U, 4), np.float32); cv2.ellipse(z_ := t.astype(np.uint8).copy(), (57 * U, 53 * U), (13, 16), 0, 180, 360, (24, 12, 6, 255), 11, cv2.LINE_AA); cv2.ellipse(z_, (57 * U, 53 * U), (13, 16), 0, 180, 360, (206, 200, 190, 255), 5, cv2.LINE_AA)
t = z_.astype(np.float32); forma(t, [(52.5, 53), (61.5, 53), (61.5, 61), (52.5, 61)], (244, 172, 60)); forma(t, [(56.5, 55.5), (57.5, 55.5), (57.5, 58.5), (56.5, 58.5)], (40, 20, 8), grueso=3); pega(o, t, 0, 166)
guardar(o, MC / "container/cartography_table.png")

# Libro de recetas: panel, pestañas, filtro, huecos y flechas de página
EL = 5.97; q = panel(147, 166, PANEL); q[8 * U:157 * U, 8 * U:139 * U, :3] = madera(131 * U, 149 * U, (62, 42, 30))
marco(q, 8 * U - 3, 8 * U - 3, 131 * U + 6, 149 * U + 6, [(28, 14, 7), (128, 74, 28), (28, 14, 7)])
q[11 * U:26 * U, 23 * U:107 * U, :3] = (16, 9, 6); marco(q, 23 * U, 11 * U, 84 * U, 15 * U, [(28, 14, 7), (214, 150, 80), (150, 92, 40), (28, 14, 7)]); q[28 * U:28 * U + 2, 9 * U:138 * U, :3] *= .5; q[133 * U:133 * U + 2, 9 * U:138 * U, :3] *= .5
z = LIBRO[204:288, 344:428]; v = cv2.cvtColor(z, cv2.COLOR_RGB2HSV); m = ((v[..., 2] > 125)).astype(np.uint8); m = cv2.morphologyEx(cv2.dilate(m, np.ones((5, 5), np.uint8)), cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8))
z = cv2.resize(limpio(z, m), (13 * U, 13 * U), interpolation=cv2.INTER_AREA); a = np.clip(z[..., 3:] / 255, 0, 1); s = q[12 * U:25 * U, 9 * U + 2:22 * U + 2]; s[..., :3] = s[..., :3] * (1 - a) + z[..., :3] * a
o = np.zeros((1024, 1024, 4), np.float32); pega(o, q, 1, 1)
for x, w, tono in ((153, 31, (92, 54, 30)), (188, 35, (142, 88, 46))):      # pestañas: sin elegir y elegida; por la derecha se unen al libro
    t = np.dstack([madera((w + 6) * U, 27 * U, tono), np.full((27 * U, (w + 6) * U), 255.0)]).astype(np.float32); marco(t, 0, 0, (w + 6) * U, 27 * U, ORO[:2] + ORO[3:12:2] + ORO[12:], 10); pega(o, t[:, :w * U], x, 2)
f = np.asarray(Image.fromarray(LIBRO[201:291, 981:1146]).resize((26 * U, 16 * U), Image.LANCZOS)).astype(np.float32); liso = np.dstack([madera(26 * U, 16 * U, (150, 98, 48)), np.full((64, 104), 255.0)]).astype(np.float32); marco(liso, 0, 0, 104, 64, DORADO)
cubo_ = f[6:58, 47:98]; v = cubo_.astype(np.uint8); yy, xx = np.mgrid[0:52, 0:51]; mcubo = (np.abs(xx - 25.5) / 24 * .5 + np.abs(yy - 25.5) / 26 <= 1.0) & (np.abs(xx - 25.5) < 24)
def filtro(on, horno_, sobre):
    t = liso.copy()
    if horno_:
        k = t[10:54, 52:94]; k[..., :3] = piedra(42, 44, (134, 132, 128)); marco(k, 0, 0, 42, 44, [(24, 12, 6), (176, 172, 166)]); k[8:12, 8:34, :3] = (50, 46, 44); k[22:38, 9:33, :3] = (24, 12, 6); k[28:38, 12:30, :3] = (244, 130, 30); k[32:38, 16:26, :3] = (255, 222, 96)
    else: s_ = t[6:58, 47:98]; s_[mcubo, :3] = cubo_[mcubo]
    if on:
        for col, g_ in (((14, 34, 10), 12), ((104, 214, 62), 6)): cv2.polylines(z_ := t[..., :3].astype(np.uint8).copy(), [np.int32([(13, 34), (22, 44), (39, 20)])], False, col, g_, cv2.LINE_AA); t[..., :3] = z_
    else: equis(t, 6.5, 8, 3)
    return luz(t) if sobre else t
for v0, h_ in ((41, False), (182, True)):
    for a in (0, 1):
        for b in (0, 1): pega(o, filtro(a, h_, b), 152 + 28 * a, v0 + 18 * b)
ROJO = [(28, 14, 7), (228, 84, 46), (196, 58, 32), (140, 36, 22), (28, 14, 7)]; CLARO = [(28, 14, 7), (255, 244, 222), (236, 214, 178), (190, 156, 112), (28, 14, 7)]
def celda(n, colores, fondo_=(70, 49, 35)): t = np.dstack([madera(n * U, n * U, fondo_), np.full((n * U, n * U), 255.0)]).astype(np.float32); marco(t, 1, 1, n * U - 2, n * U - 2, colores); return t
for a, col in enumerate((CLARO, ROJO)):
    for b in (0, 1):
        t = celda(25, col, (92, 68, 48) if a == 0 else (70, 49, 35))
        if b:                                                  # varias recetas en el mismo hueco
            for x in (70, 79, 88): cv2.circle(z_ := t.astype(np.uint8).copy(), (x, 89), 3, (255, 206, 90, 255), -1, cv2.LINE_AA); t = z_.astype(np.float32)
        pega(o, t, 29 + 25 * a, 206 + 25 * b)
for a, col in enumerate((CLARO, ROJO)):
    for h_ in (0, 1):
        for b in (0, 1):
            t = celda(24, col, (92, 68, 48) if a == 0 else (84, 46, 36))
            if h_: marco(t, 8 * U - 4, 8 * U - 4, 8 * U + 8, 8 * U + 8, [(150, 92, 40)] * 2)
            else:
                for k in (9, 15): t[3 * U:21 * U, k * U - 1:k * U + 1, :3] = (150, 92, 40); t[k * U - 1:k * U + 1, 3 * U:21 * U, :3] = (150, 92, 40)
            pega(o, luz(t) if b else t, 152 + 26 * a, (130 if h_ else 78) + 26 * b)
t = panel(32, 32, (92, 58, 34)); pega(o, t, 82, 208)
for b in (0, 1):
    for a in (0, 1):
        t = np.zeros((18 * U, 13 * U, 4), np.float32); pts = [(2, 1.5), (11.5, 8.5), (2, 15.5)]; forma(t, [(13 - x, y) for x, y in pts] if a else pts, (255, 226, 130) if b else (240, 164, 56)); pega(o, t, 1 + 13 * a, 208 + 18 * b)
guardar(o, MC / "recipe_book.png")

# Dragones y hojas de cada boceto
EM = 5.2; d, x0, y0 = silueta(MESA, [(453,100),(480,73),(520,50),(570,36),(625,28),(633,22),(655,24),(663,33),(655,45),(657,65),(672,88),(695,102),(702,108),(700,75),(703,66),(716,68),(718,40),(728,22),(750,12),(758,18),(752,45),(768,33),(780,28),(795,35),(805,38),(812,48),(835,28),(858,17),(867,30),(858,60),(842,80),(865,84),(852,100),(858,118),(845,124),(880,122),(905,95),(918,65),(908,58),(925,52),(945,60),(1000,68),(1050,92),(1085,125),(1107,148),(1102,152),(1060,135),(1035,140),(1020,156),(960,162),(908,152),(903,162),(890,170),(876,175),(866,168),(850,174),(828,165),(822,152),(770,155),(745,158),(715,150),(700,137),(692,146),(680,140),(660,150),(640,145),(625,130),(618,125),(595,118),(570,126),(552,102),(520,88),(480,90)])
adorno("mesa", "dragon-mesa", d, (x0 - 205) / EM, (y0 - 170) / EM + 1.4, EM)
for n, a, b, c_, d_ in (("mesa-arriba-izq", 183, 108, 290, 298), ("mesa-arriba-der", 940, 140, 1134, 310), ("mesa-medio-izq", 172, 365, 264, 512), ("mesa-bajo-izq", 165, 530, 245, 642), ("mesa-medio-der", 1055, 500, 1152, 642), ("mesa-abajo-izq", 172, 928, 310, 1090)): adorno("mesa", n, hojas(MESA, a, b, c_, d_, [(1055, 588, 1092, 642)] if n == "mesa-medio-der" else ()), (a - 205) / EM, (b - 170) / 5.27, EM)
EH = 5.6; d, x0, y0 = silueta(HORNO, [(544,125),(560,100),(600,65),(650,38),(700,22),(745,20),(760,28),(758,42),(765,70),(785,95),(805,110),(808,75),(825,55),(823,45),(832,22),(855,8),(862,14),(858,45),(870,40),(895,30),(898,45),(912,42),(940,28),(963,20),(968,35),(955,65),(938,82),(945,90),(976,86),(968,100),(955,108),(968,122),(955,130),(985,122),(1003,100),(1010,75),(1002,55),(1020,48),(1040,45),(1090,50),(1150,80),(1195,120),(1230,172),(1226,177),(1200,155),(1160,145),(1130,155),(1118,182),(1100,165),(1060,155),(1010,150),(995,158),(985,165),(970,165),(960,182),(945,199),(915,195),(905,178),(905,165),(890,160),(860,160),(835,160),(815,150),(800,135),(775,132),(765,145),(745,152),(725,145),(715,132),(690,125),(655,133),(640,115),(610,105),(575,110)])
adorno("horno", "dragon-horno", d, 56 + (x0 - 544) / EH, (y0 - 165) / EH, EH)
for n, a, b, c_, d_ in (("horno-arriba-izq", 160, 125, 314, 352), ("horno-arriba-der", 992, 143, 1144, 368), ("horno-medio-izq", 172, 525, 276, 698), ("horno-medio-der", 1026, 536, 1142, 700), ("horno-abajo-izq", 192, 982, 316, 1094), ("horno-abajo-der", 1050, 1033, 1144, 1106)): adorno("horno", n, hojas(HORNO, a, b, c_, d_), (a - 223) / 4.97, (b - 165) / 5.4, 5.4)
d, x0, y0 = silueta(LIBRO, [(497,125),(510,100),(550,60),(600,35),(660,15),(705,8),(715,3),(730,15),(718,25),(720,50),(735,80),(755,100),(765,75),(785,58),(778,45),(785,25),(800,12),(818,8),(815,25),(808,45),(830,32),(855,26),(872,38),(895,22),(910,11),(922,22),(915,55),(898,75),(905,85),(925,82),(918,95),(905,105),(918,115),(945,112),(965,95),(975,65),(975,45),(964,40),(980,25),(1000,33),(1050,30),(1110,48),(1160,85),(1190,125),(1206,150),(1200,154),(1180,130),(1140,118),(1110,130),(1100,150),(1090,135),(1050,128),(1010,140),(985,142),(982,155),(965,168),(925,177),(895,172),(892,155),(880,150),(850,155),(815,160),(780,152),(755,140),(740,150),(730,160),(715,170),(690,172),(660,165),(652,145),(650,125),(645,118),(615,132),(600,110),(560,105),(520,118)])
adorno("libro", "dragon-libro", d, (x0 - 323) / EL, (y0 - 150) / EL, EL)
for n, a, b, c_, d_ in (("libro-arriba-izq", 250, 94, 406, 192), ("libro-arriba-der", 1000, 125, 1102, 192), ("libro-pestana", 276, 290, 360, 394), ("libro-medio-der", 1146, 412, 1228, 560), ("libro-abajo-izq", 228, 960, 388, 1184), ("libro-abajo-der", 1043, 1028, 1224, 1174)): adorno("libro", n, hojas(LIBRO, a, b, c_, d_), (a - 323) / EL, (b - 150) / EL, EL)

(RES / "assets/quesitos_interfaz/adornos.txt").write_text("\n".join(lista) + "\n", encoding="utf-8")
print("\n".join(lista))
