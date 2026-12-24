"""Genera la carta y el icono de cada fusion a partir del arte de su Base y su Catalizador
(placeholder hasta que exista arte final). Uso: python3 Herramientas/generar_cartas_fusion.py (desde la raiz).
Fusion nueva: una linea en FUSIONES = (carta base, carta catalizador, icono base, icono catalizador, color)."""
from PIL import Image, ImageDraw
C, I = 'assets/sprites/CartaMejora/', 'assets/iconos_mejoras/icono_'
FUSIONES = {
 'AgujeroNegro': ('CartaMejora_DetonadorAbisal_01', 'CartaMejora_AtraccionGravitatoria_01', 'DetonadorAbisal', 'AtraccionGravitatoria', (150, 90, 255)),
 'AuroraPrismatica': ('CartaMejora_SalvaPrismatica_01', 'CartaMejora_Resonancia_01', 'SalvaPrismatica', 'Resonancia', (90, 230, 220)),
 'FestinPlaga': ('CartaMejora_PlagaInfernal_01', 'CartaMejora_InstintoSupervivencia_01', 'PlagaInfernal', 'InstintoSupervivencia', (255, 80, 130)),
 'FisionCadena': ('CartaMejora_DispersionNuclear_01', 'CartaMejora_ReaccionCadena_01', 'DispersionNuclear', 'ReaccionCadena', (190, 255, 80)),
 'InfiernoEterno': ('CartaMejora_FuegoVoraz_01', 'CartaMejora_VenganzaIgnea_01', 'FuegoVoraz', 'VenganzaIgnea', (255, 90, 40)),
 'JauriaAstral': ('CartaMejora_CazadorAdaptativo_01', 'CartaMejora_NucleoReforzado_01', 'CazadorAdaptativo', 'NucleoReforzado', (110, 170, 255)),
 'SolesRadiactivos': ('CartaMejora_EsferasIgneas_01', 'CartaMejora_PlagaInfernal_01', 'EsferasIgneas', 'PlagaInfernal', (140, 255, 90)),
 'Supernova': ('CartaMejora_ExplosionNuclear_01', 'CartaMejora_CosechaGuerra_01', 'ExplosionNuclear', 'CosechaGuerra', (255, 200, 60)),
 'HojasTartaro': ('HojaHades_Tartaro_original', 'CartaMejora_PerforacionInfernal_01', 'HojasHades', 'PerforacionInfernal', (255, 60, 60)),
}
CINTAS = {'Fusion': (226, 40, 78), 'Fusionable': (34, 120, 196)}  # sello de las cartas (objeto CartaSello)
PANEL = (12, 14, 188, 166)
mezcla = lambda a, b, k: tuple(round(x + (y - x) * k) for x, y in zip(a, b))

def dibujo(carta):
    """Solo el dibujo blanco/gris del panel, como mascara."""
    c = Image.open(C + carta + '.png').convert('RGBA').crop(PANEL); m = Image.new('L', c.size, 0)
    p, q = c.load(), m.load()
    for y in range(c.height):
        for x in range(c.width):
            r, g, b, a = p[x, y]
            if a and max(r, g, b) - min(r, g, b) < 30 and r >= 115: q[x, y] = r
    return m

def carta(nombre, base, cat, color):
    c = Image.open(C + base + '.png').convert('RGBA'); w, h = PANEL[2] - PANEL[0], PANEL[3] - PANEL[1]
    panel = Image.new('RGBA', (w, h)); p, m = panel.load(), dibujo(base); q = m.load()
    for y in range(h):
        for x in range(w):  # aura en escalones de 4 px, al estilo del resto del arte
            d = min(1, (((x // 4 * 4 - w / 2) / (w / 2)) ** 2 + ((y // 4 * 4 - h / 2) / (h / 2)) ** 2) ** .5)
            v = q[x, y]
            p[x, y] = (mezcla(color, (255, 255, 255), max(0, (v - 115) / 140)) if v else mezcla(mezcla(color, (40, 30, 50), .45), (50, 44, 52), round(d * 6) / 6)) + (255,)
    mini = dibujo(cat); mini = mini.crop(mini.getbbox()); k = 46 / max(mini.size)
    mini = mini.resize((max(1, round(mini.width * k)), max(1, round(mini.height * k))), Image.BOX)
    d = ImageDraw.Draw(panel); d.rectangle((w - 58, h - 58, w - 4, h - 4), fill=(38, 30, 46, 255), outline=(255, 215, 106, 255), width=2)
    panel.paste(Image.new('RGBA', mini.size, mezcla(color, (255, 255, 255), .6) + (255,)), (w - 31 - mini.width // 2, h - 31 - mini.height // 2), mini.point(lambda v: 255 if v > 70 else 0))
    c.paste(panel, PANEL[:2]); c.save(C + 'Fusion_' + nombre + '.png')

def icono(nombre, base, cat, color):
    b = Image.open(I + base + '.png').convert('RGBA'); p = b.load()
    for y in range(b.height):
        for x in range(b.width):
            r, g, bl, a = p[x, y]
            if r > 180 and 60 < g < 125 and bl < 90: p[x, y] = mezcla(color, (30, 16, 40), .35) + (a,)
    b.alpha_composite(Image.open(I + cat + '.png').convert('RGBA').resize((40, 40), Image.LANCZOS), (55, 55)); b.save(I + nombre + '.png')

def cinta(nombre, color, W=100, H=24):
    """Cinta de 100x24 (se guarda x2) con puntas dobladas y borde dorado, para el texto FUSION / FUSIONABLE."""
    im = Image.new('RGBA', (W, H)); d = ImageDraw.Draw(im); osc, luz = mezcla(color, (20, 10, 30), .55), mezcla(color, (255, 255, 255), .35)
    for lado in (0, 1):
        x = lambda v: W - 1 - v if lado else v
        d.polygon([(x(0), 6), (x(12), 6), (x(12), H - 1), (x(0), H - 1), (x(5), 14)], fill=osc + (255,), outline=(24, 16, 30, 255))
    d.rectangle((6, 0, W - 7, H - 5), fill=(24, 16, 30, 255)); d.rectangle((7, 1, W - 8, H - 6), fill=(255, 215, 106, 255))
    d.rectangle((9, 3, W - 10, H - 8), fill=color + (255,)); d.rectangle((9, 3, W - 10, 4), fill=luz + (255,)); d.rectangle((9, H - 9, W - 10, H - 8), fill=osc + (255,))
    im.resize((W * 2, H * 2), Image.NEAREST).save(C + 'Sello_' + nombre + '.png')

if __name__ == '__main__':
    for n, (b, c, ib, ic, col) in FUSIONES.items():
        carta(n, b, c, col)
        icono(n, ib, ic, col)
    for n, col in CINTAS.items(): cinta(n, col)
    print(len(FUSIONES), 'fusiones')
