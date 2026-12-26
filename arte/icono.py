"""Saca el icono de Quesitos de la captura aprobada: quita la flecha del acceso directo, el fondo y el nombre.
Uso: python arte/icono.py    (necesita opencv, numpy y pillow)"""
import pathlib, cv2, numpy as np
from PIL import Image
raiz = pathlib.Path(__file__).resolve().parents[1]
F = np.asarray(Image.open(raiz / "arte/icono-captura.png").convert("RGB")).astype(np.float32); H, W = F.shape[:2]
# La flecha se tapa con las hojas del otro lado, en espejo
EJE = 1294; espejo = np.zeros_like(F); espejo[:, EJE - W + 1:W] = F[:, EJE - W + 1:W][:, ::-1]
hojas = [(20,306),(112,306),(150,285),(190,300),(230,310),(262,282),(318,284),(345,345),(420,360),(424,385),(400,405),(436,450),(438,508),(400,512),(378,548),(340,524),(275,552),(200,500),(130,560),(20,560)]
m = np.zeros((H, W), np.uint8); cv2.fillPoly(m, [np.int32([(x / 1.5 + 230, y / 1.5 + 560) for x, y in hojas])], 255); m = cv2.GaussianBlur(m, (0, 0), 1.2)[..., None] / 255
F = F * (1 - m) + espejo * m; I = F.clip(0, 255).astype(np.uint8)[..., ::-1].copy()
# Recorte
g = np.full((H, W), cv2.GC_BGD, np.uint8); g[30:965, 145:1140] = cv2.GC_PR_BGD
cv2.ellipse(g, (646, 640), (350, 320), 0, 0, 360, cv2.GC_PR_FGD, -1); cv2.ellipse(g, (646, 645), (325, 285), 0, 0, 360, cv2.GC_FGD, -1); cv2.ellipse(g, (640, 270), (170, 130), 0, 0, 360, cv2.GC_FGD, -1)
for p in ([(300,290),(420,320),(370,470),(300,540),(230,520),(185,590),(200,450)], [(840,150),(960,200),(1060,330),(1105,460),(1000,400),(990,470),(920,400),(850,340)], [(350,170),(440,170),(440,230),(350,200)], [(650,70),(700,70),(730,140),(660,130)]): cv2.fillPoly(g, [np.int32(p)], cv2.GC_FGD)
cv2.grabCut(I, g, None, np.zeros((1, 65)), np.zeros((1, 65)), 8, cv2.GC_INIT_WITH_MASK)
f = np.isin(g, (1, 3)).astype(np.uint8); f = cv2.morphologyEx(f, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8)); n, et, est, _ = cv2.connectedComponentsWithStats(f); f = (et == 1 + est[1:, 4].argmax()).astype(np.uint8)
al = np.clip((cv2.GaussianBlur(f * 255.0, (0, 0), 1.6) - 70) / 150, 0, 1) * 255
o = Image.fromarray(np.dstack([I[..., ::-1], al]).astype(np.uint8), "RGBA"); o = o.crop(o.getbbox()); L = round(max(o.size) * 1.02); c = Image.new("RGBA", (L, L)); c.paste(o, ((L - o.width) // 2, (L - o.height) // 2))
r = lambda t: c.resize((t, t), Image.LANCZOS)
r(512).save(raiz / "arte/png/icono-512.png")
T = (256, 128, 64, 48, 40, 32, 24, 20, 16); r(256).save(raiz / "instalador/recursos/quesitos.ico", sizes=[(t, t) for t in T], append_images=[r(t) for t in T[1:]])
ui = raiz / "pack/config/fancymenu/assets/quesitos/icono"; ui.mkdir(parents=True, exist_ok=True)
for t in (16, 32): r(t).save(ui / f"{t}.png")
