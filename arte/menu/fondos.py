"""Quita los textos y el botón pintados en la imagen de conexión para usarla de fondo.
Uso: python arte/menu/fondos.py     lee arte/pantalla-conexion.png y escribe arte/fondo-conexion.png"""
import pathlib, cv2, numpy as np
from PIL import Image
arte = pathlib.Path(__file__).resolve().parents[1]
leer = lambda n: np.asarray(Image.open(arte / n).convert("RGB")).astype(np.float32)

def ajustar(im, fuente, m):
    """Pone 'fuente' donde m=1 igualando su color con el borde, de lo lejano a lo cercano."""
    fuera = 1 - m; dif = (im - fuente) * fuera[..., None]; corr = np.zeros_like(im)
    for s in (60, 30, 15, 8, 4):
        p = cv2.GaussianBlur(fuera, (0, 0), s); loc = cv2.GaussianBlur(dif, (0, 0), s) / np.maximum(p, 1e-4)[..., None]
        k = np.clip(p * 2, 0, 1)[..., None]; corr = corr * (1 - k) + loc * k
    suave = np.clip(cv2.GaussianBlur(cv2.dilate(m, np.ones((5, 5))), (0, 0), 2.5), 0, 1)[..., None]
    return np.clip(im * (1 - suave) + (fuente + corr) * suave, 0, 255)
def clonar(im, x0, y0, x1, y1, dx, dy):
    m = np.zeros(im.shape[:2], np.float32); m[y0:y1, x0:x1] = 1
    return ajustar(im, np.roll(im, (-dy, -dx), (0, 1)), m)
d = leer("pantalla-conexion.png")
d = clonar(d, 548, 322, 1186, 378, -40, -64)
d = clonar(d, 660, 416, 1070, 474, -20, -44 - 14)
d = clonar(d, 572, 514, 1160, 608, 0, 96)
Image.fromarray(d.astype(np.uint8)).save(arte / "fondo-conexion.png")
