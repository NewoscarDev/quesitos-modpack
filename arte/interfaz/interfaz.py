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

(RES / "assets/quesitos_interfaz/adornos.txt").write_text("\n".join(lista) + "\n", encoding="utf-8")
print("\n".join(lista))
