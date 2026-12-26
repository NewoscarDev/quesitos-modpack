"""Da movimiento al paisaje del menú doblando unos píxeles la propia ilustración.
Uso: python arte/menu/vida.py    (después de piezas.py)"""
import json, pathlib, cv2, numpy as np
from concurrent.futures import ThreadPoolExecutor
from PIL import Image
raiz = pathlib.Path(__file__).resolve().parents[2]; sal = raiz / "pack/config/fancymenu/assets/quesitos/vida"; sal.mkdir(parents=True, exist_ok=True)
F = np.asarray(Image.open(raiz / "arte/menu-paisaje.png").convert("RGB").resize((1920, 1080), Image.LANCZOS))
PASOS, MS = 40, 80
tope = lambda v: np.clip(v, 0, 1)
suave = lambda v: tope(v) ** 2 * (3 - 2 * tope(v))

def silueta(caja, dentro, seguro=()):
    x0, y0, x1, y1 = caja; r = F[y0:y1, x0:x1, ::-1].copy(); m = np.zeros(r.shape[:2], np.uint8)
    for x, y, rad in seguro: cv2.circle(m, (x, y), rad, 1, -1)
    sem = m.copy(); a, b, c, d = dentro; g = np.full_like(m, cv2.GC_BGD); g[b:d, a:c] = cv2.GC_PR_FGD; g[sem > 0] = cv2.GC_FGD
    cv2.grabCut(r, g, None, np.zeros((1, 65)), np.zeros((1, 65)), 6, cv2.GC_INIT_WITH_MASK)
    f = np.isin(g, (1, 3)).astype(np.uint8); n, et, est, _ = cv2.connectedComponentsWithStats(f); f = (et == 1 + est[1:, 4].argmax()).astype(np.uint8)
    return cv2.morphologyEx(f, cv2.MORPH_CLOSE, np.ones((7, 7)))
def animar(nombre, caja, mascara, margen, campo, extra=None):
    x0, y0, x1, y1 = caja; r = F[y0:y1, x0:x1].astype(np.float32); h, w = r.shape[:2]; Y, X = np.mgrid[0:h, 0:w].astype(np.float32)
    lejos = cv2.distanceTransform(1 - mascara, cv2.DIST_L2, 5); T = suave(1 - lejos / margen)
    borde = np.minimum(np.minimum(X, w - 1 - X) if x0 > 0 else w - 1 - X, np.minimum(Y, h - 1 - Y) if y0 > 0 else h - 1 - Y); T = T * suave(borde / 10)
    campos = [tuple(cv2.GaussianBlur((c * T).astype(np.float32), (0, 0), 3) for c in campo(X, Y, 2 * np.pi * i / PASOS)) for i in range(PASOS)]
    toca = np.max([np.hypot(*c) for c in campos], 0) > .25
    alfa = np.clip(cv2.GaussianBlur(cv2.dilate(toca.astype(np.float32), np.ones((9, 9))), (0, 0), 2) * 255, 0, 255) * (borde >= 1)
    def cuadro(i):
        dx, dy = campos[i]; q = extra(r.copy(), i) if extra else r
        g = cv2.remap(q, X - dx, Y - dy, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
        g = np.clip(np.round(g / 4) * 4, 0, 255); g[alfa < 1] = 0                   # colores en pasos de 4: pesa bastante menos y no se nota
        return Image.fromarray(np.dstack([g, alfa]).astype(np.uint8), "RGBA")
    with ThreadPoolExecutor() as e: c = list(e.map(cuadro, range(PASOS)))
    f = sal / f"{nombre}.apng"; c[0].save(f, format="PNG", save_all=True, append_images=c[1:], duration=MS, loop=0, disposal=0, blend=0)
    print(nombre, c[0].size, round(f.stat().st_size / 1e6, 1), "MB"); return nombre, caja

def volador():
    caja = (1040, 0, 1720, 340); m = silueta(caja, (12, 36, 650, 330), ((290, 250, 18), (190, 235, 22), (400, 130, 18), (90, 245, 8), (590, 225, 8), (480, 280, 4)))
    def campo(X, Y, t):
        a = tope((225 - Y) / 170) ** 1.2 * tope((X - 245) / 110); b = tope((150 - X) / 125) ** 1.2; c = tope((X - 420) / 200) * tope((Y - 185) / 30)
        return X * 0, 3.5 * np.sin(t) + 11 * a * np.sin(t + .9) + 8 * b * np.sin(t + .9) + 4 * c * np.sin(t - 1.1)
    return animar("dragon-volador", caja, m, 26, campo)
def tumbado():
    caja = (0, 640, 440, 960); m = silueta(caja, (0, 14, 398, 262), ((110, 180, 30), (290, 150, 30), (300, 235, 12), (150, 60, 12), (40, 80, 20), (330, 200, 25)))
    ojos = (((298, 196), (31, 25), 8), ((381, 185), (7, 20), 4)); cierre = {28: .45, 29: .9, 30: 1, 31: .75, 32: .35}
    r = F[640:960, 0:440].copy(); tapa = np.zeros(r.shape[:2], np.uint8)
    for (cx, cy), (rx, ry), giro in ojos: cv2.ellipse(tapa, (cx, cy), (rx + 5, ry + 5), giro, 0, 360, 255, -1)
    piel = cv2.GaussianBlur(cv2.inpaint(r, tapa, 9, cv2.INPAINT_TELEA), (0, 0), 4).astype(np.float32)      # el párpado sale de la piel de alrededor
    def parpadeo(q, i):
        p = cierre.get(i, 0)
        if not p: return q
        for (cx, cy), (rx, ry), giro in ojos:
            z = 4; h, w = q.shape[:2]; ojo = np.zeros((h * z, w * z), np.uint8); cv2.ellipse(ojo, (cx * z, cy * z), (rx * z, ry * z), giro, 0, 360, 255, -1)
            yy, xx = np.mgrid[0:h * z, 0:w * z] / z; linea = cy - ry + 2 * ry * p * .86 - 5 * p * ((xx - cx) / rx) ** 2 + 2
            parpado = cv2.resize(((ojo > 0) & (yy < linea)).astype(np.float32), (w, h), interpolation=cv2.INTER_AREA)[..., None]
            raya = cv2.resize(((ojo > 0) & (np.abs(yy - linea) < 1.7)).astype(np.float32), (w, h), interpolation=cv2.INTER_AREA)[..., None]
            q = q * (1 - parpado) + np.clip(piel * 1.06, 0, 255) * parpado; q = q * (1 - raya) + np.array((14, 11, 24), np.float32) * raya
        return q
    return animar("dragon-tumbado", caja, m, 16, lambda X, Y, t: (X * 0, -3.2 * tope((248 - Y) / 130) * (.5 + .5 * np.sin(t))), parpadeo)
def barco():
    caja = (1510, 670, 1800, 950); m = silueta(caja, (24, 20, 264, 264), ((170, 120, 30), (130, 238, 8), (210, 238, 8), (176, 45, 3)))
    def campo(X, Y, t):
        g = np.deg2rad(1.1) * np.sin(t); v = tope((X - 110) / 60) * tope((215 - Y) / 40)
        return -(Y - 245) * g, (X - 145) * g * .8 + 2 * np.sin(t + 1) + 1.6 * v * np.sin(X / 16 - 2 * t)
    return animar("barco", caja, m, 14, campo)
(sal.parent.parent.parent.parent.parent.parent / "arte/menu/vida.json").write_text(json.dumps(dict(f() for f in (volador, tumbado, barco))), encoding="utf-8")
