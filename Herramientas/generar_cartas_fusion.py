"""Genera la carta y el icono de cada fusion a partir del arte de su Base y su Catalizador
(placeholder hasta que exista arte final). Uso: python3 Herramientas/generar_cartas_fusion.py (desde la raiz).
Fusion nueva: una linea en FUSIONES = (carta base, carta catalizador, icono base, icono catalizador, color)."""
from PIL import Image, ImageDraw
C, I = 'assets/sprites/CartaMejora/', 'assets/iconos_mejoras/icono_'
FUSIONES = {
 'AgujeroNegro': ('Detonador abismal', 'Atracción gravitatoria ', 'DetonadorAbisal', 'AtraccionGravitatoria', (150, 90, 255)),
 'AuroraPrismatica': ('Salva prismática', 'Núcleo de resonancia ', 'SalvaPrismatica', 'Resonancia', (90, 230, 220)),
 'FestinPlaga': ('Quemadura radioactiva  (peste infernal)', 'Instinto de supervivencia ', 'PlagaInfernal', 'InstintoSupervivencia', (255, 80, 130)),
 'FisionCadena': ('Dispersión nuclear ', 'Reacción en cadena ', 'DispersionNuclear', 'ReaccionCadena', (190, 255, 80)),
 'InfiernoEterno': ('Fuego voras', 'Vengansa ingnea', 'FuegoVoraz', 'VenganzaIgnea', (255, 90, 40)),
 'JauriaAstral': ('Cazador adaptativo', 'Instinto letal', 'CazadorAdaptativo', 'NucleoReforzado', (110, 170, 255)),
 'SolesRadiactivos': ('Esferas igneas', 'Quemadura radioactiva  (peste infernal)', 'EsferasIgneas', 'PlagaInfernal', (140, 255, 90)),
 'Supernova': ('Exploción nuclear', 'Cosecha de guerra', 'ExplosionNuclear', 'CosechaGuerra', (255, 200, 60)),
 'HojasTartaro': (None, None, 'HojasHades', 'PerforacionInfernal', (255, 60, 60)),
}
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

if __name__ == '__main__':
    for n, (b, c, ib, ic, col) in FUSIONES.items():
        if b: carta(n, b, c, col)
        icono(n, ib, ic, col)
    print(len(FUSIONES), 'fusiones')
