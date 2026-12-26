"""Dibuja, píxel a píxel, los botones y barras de las demás pantallas.
Uso: python arte/menu/botones.py    (después de piezas.py)"""
import pathlib, numpy as np
from PIL import Image, ImageDraw, ImageFont
sal = pathlib.Path(__file__).resolve().parents[2] / "pack/config/fancymenu/assets/quesitos/ui"; sal.mkdir(parents=True, exist_ok=True)
NEGRO, ORO, BRONCE, SOMBRA = (22, 14, 14), (236, 172, 78), (158, 98, 44), (84, 50, 28)

def tabla(w, h, base, borde, luz=0, margen=0, chapas=True):
    a = np.zeros((h, w, 4), np.uint8); m = margen; r = np.random.default_rng(7)
    H, W = h - 2 * m, w - 2 * m; c = np.zeros((H, W, 3), np.float32) + base
    for y in range(H): c[y] += r.integers(-5, 6)                               # veta de la madera
    for _ in range(W * H // 90):
        y, x, l = r.integers(2, max(3, H - 2)), r.integers(0, W), r.integers(5, 18); c[y, x:x + l] += r.choice([-9, 7])
    c += luz; c[0] = c[-1] = NEGRO; c[:, 0] = c[:, -1] = NEGRO
    c[1, 1:-1] = borde; c[-2, 1:-1] = np.array(base) * .55; c[1:-1, 1] = np.array(borde) * .62; c[1:-1, -2] = np.array(borde) * .62
    if chapas:
        for sy in (0, 1):
            for sx in (0, 1):
                z = c[::-1] if sy else c; z = z[:, ::-1] if sx else z
                z[1, 1:5] = ORO; z[1:5, 1] = ORO; z[2, 2:4] = BRONCE; z[3, 2] = BRONCE; z[2, 2] = ORO if luz else BRONCE; z[4, 2] = z[2, 4] = SOMBRA
    a[m:h - m, m:w - m, :3] = np.clip(c, 0, 255); a[m:h - m, m:w - m, 3] = 255
    return Image.fromarray(a, "RGBA")
# El normal deja 1 píxel libre alrededor y el iluminado lo ocupa: al pasar el ratón, crece
tabla(200, 20, (94, 76, 70), (190, 128, 62), margen=1).save(sal / "boton.png")
tabla(200, 20, (122, 90, 66), (255, 206, 110), luz=12).save(sal / "boton-luz.png")
tabla(200, 20, (56, 50, 52), (84, 74, 70), margen=1, chapas=False).save(sal / "boton-apagado.png")
tabla(200, 20, (62, 42, 36), (150, 98, 50), margen=1).save(sal / "deslizador.png")
tabla(8, 20, (150, 144, 140), (222, 214, 204), chapas=False).save(sal / "tirador.png")
tabla(8, 20, (214, 160, 78), (255, 226, 150), chapas=False).save(sal / "tirador-luz.png")

# Barra de carga: marco claro, interior translúcido y relleno de queso
def barra(w, h):
    a = np.zeros((h, w, 4), np.uint8); a[2:-2, 2:-2] = (40, 24, 40, 165); b = (250, 240, 222, 255)
    a[0:2, 2:-2] = a[-2:, 2:-2] = b; a[2:-2, 0:2] = a[2:-2, -2:] = b
    q = np.zeros((h, w, 4), np.uint8); f = np.linspace(0, 1, h - 8)[:, None, None]
    q[4:-4, 4:-4, :3] = np.array([255, 214, 92]) * (1 - f) + np.array([226, 146, 36]) * f; q[4:-4, 4:-4, 3] = 255
    r = np.random.default_rng(5)
    for x in range(12, w - 12, 13):                                              # agujeros del queso
        t = r.integers(2, 4); y = r.integers(5, h - 4 - t); q[y:y + t, x:x + t + 1, :3] = (196, 116, 26)
    return Image.fromarray(a, "RGBA"), Image.fromarray(q, "RGBA")
m, q = barra(448, 20); m.save(sal / "barra.png"); q.save(sal / "barra-queso.png")
v = np.zeros((20, 448, 4), np.uint8); v[4:-4, 4:-4] = (46, 138, 52, 255); v[4:7, 4:-4] = (84, 178, 78, 255); Image.fromarray(v, "RGBA").save(sal / "barra-memoria.png")

# Adorno dorado a los lados del título de Opciones (120 x 18 = 60 x 9 en el juego); la joya queda del lado del título
a = np.zeros((9, 60, 4), np.uint8)
for x in range(50): a[4, x] = (*ORO, int(255 * min(1, x / 34))); a[5, x] = (*SOMBRA, int(200 * min(1, x / 34)))
for d, c in ((4, SOMBRA), (3, ORO), (2, BRONCE), (1, (255, 236, 170))):
    for y in range(9):
        for x in range(60):
            if abs(x - 53) + abs(y - 4) <= d: a[y, x] = (*c, 255)
o = Image.fromarray(a, "RGBA").resize((120, 18), Image.NEAREST); o.save(sal / "adorno-izq.png"); o.transpose(Image.FLIP_LEFT_RIGHT).save(sal / "adorno-der.png")

# Versión del juego, abajo a la derecha mientras se abre
f = ImageFont.truetype(str(sal.parents[5] / "arte/fuentes/Andika-Regular.ttf"), 32); t = "1.20.1 - Forge 47.4.32"
im = Image.new("RGBA", (int(f.getlength(t)) + 8, 44)); g = ImageDraw.Draw(im)
g.text((6, 0), t, font=f, fill=(30, 16, 30, 220)); g.text((3, -3), t, font=f, fill=(255, 246, 230, 255)); im.save(sal / "forge.png"); print("forge", im.size)

# Sombra suave detrás del mensaje de error de conexión, para que se lea sobre el cielo
y, x = np.mgrid[-1:1:80j, -1:1:300j]; d = np.clip((1 - np.hypot(x ** 2, y)) / .85, 0, 1); d = d * d * (3 - 2 * d)
Image.fromarray(np.dstack([np.full_like(d, 44), np.full_like(d, 14), np.full_like(d, 46), 120 * d]).astype(np.uint8), "RGBA").save(sal / "sombra.png")
