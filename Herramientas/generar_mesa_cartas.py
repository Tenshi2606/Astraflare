# Arte de la Mesa de cartas (reverso, mesa, tablero que sueltan los elites) y del aviso del bestiario. Uso: python3 generar_mesa_cartas.py <carpeta_sprites>
import os, sys
from PIL import Image, ImageDraw
out=sys.argv[1]
ORO=(255,204,64,255); ORO2=(196,132,32,255); LUZ=(255,240,168,255); NEGRO=(24,16,30,255)
VINO=(92,24,44,255); VINO2=(122,34,54,255); VINO3=(62,16,36,255)
def guardar(im,e,carpeta,n):
    os.makedirs(f'{out}/{carpeta}',exist_ok=True); im.resize((im.width*e,im.height*e),0).save(f'{out}/{carpeta}/{n}.png')
LLAMA=["......#.......",".....##.......",".....###...#..","..#..####.##..",".##.######.##.",".##.#########.","#############.","##############","##############","##############",".############.",".############.","..##########..","....######...."]
def llama(im,x0,y0,e=1):
    d=ImageDraw.Draw(im)
    for y,f in enumerate(LLAMA):
        for x,c in enumerate(f):
            if c!='#': continue
            col=(255,120,32,255) if y<7 else (255,176,48,255)
            if 3<=x<=10 and y>=8: col=(255,232,120,255)
            d.rectangle([x0+x*e,y0+y*e,x0+x*e+e-1,y0+y*e+e-1],fill=col)
    for x in (4,9): d.rectangle([x0+x*e,y0+9*e,x0+x*e+e-1,y0+11*e-1],fill=NEGRO)   # ojos del gato de fuego
def marco(d,w,h,m,c): d.rectangle([m,m,w-1-m,h-1-m],outline=c)
def reverso(w,h):
    im=Image.new('RGBA',(w,h),VINO); d=ImageDraw.Draw(im)
    for y in range(h):
        for x in range(w):
            u,v=(x-w//2+y-h//2)%16,(x-w//2-y+h//2)%16
            if u==0 or v==0: d.point((x,y),VINO3)
            elif u==8 and v==8: d.point((x,y),VINO2)
    marco(d,w,h,0,NEGRO); marco(d,w,h,1,ORO); marco(d,w,h,2,ORO2); marco(d,w,h,3,NEGRO); marco(d,w,h,6,ORO2)
    for x in (6,w-11):
        for y in (6,h-11): d.rectangle([x,y,x+4,y+4],fill=ORO,outline=ORO2)
    return im
r=reverso(100,310); d=ImageDraw.Draw(r); cx,cy=50,155
d.polygon([(cx,cy-52),(cx+36,cy),(cx,cy+52),(cx-36,cy)],fill=VINO3,outline=ORO); d.polygon([(cx,cy-46),(cx+31,cy),(cx,cy+46),(cx-31,cy)],outline=ORO2)
llama(r,cx-21,cy-23,3)
for y in (52,258): d.polygon([(cx,y-9),(cx+7,y),(cx,y+9),(cx-7,y)],fill=ORO,outline=ORO2); d.point((cx-2,y-2),LUZ)
guardar(r,2,'MesaCartas','CartaReverso')
# Mesa: tapete con borde de madera
w,h=176,200; m=Image.new('RGBA',(w,h),(0,0,0,0)); d=ImageDraw.Draw(m)
d.rounded_rectangle([0,0,w-1,h-1],10,fill=NEGRO); d.rounded_rectangle([1,1,w-2,h-2],9,fill=(116,66,38,255)); d.rounded_rectangle([2,2,w-3,5],3,fill=(160,98,54,255))
for y in range(8,h-8,9): d.line([(2,y),(5,y)],fill=(88,48,30,255)); d.line([(w-6,y+4),(w-3,y+4)],fill=(88,48,30,255))
d.rounded_rectangle([6,6,w-7,h-7],6,fill=ORO2); d.rounded_rectangle([7,7,w-8,h-8],6,fill=(20,62,54,255))
for y in range(9,h-9):
    for x in range(9+(y%2),w-9,4): d.point((x,y),(26,76,64,255))
d.rounded_rectangle([11,11,w-12,h-12],4,outline=(54,122,96,255))
for x in (6,w-13):
    for y in (6,h-13): d.rectangle([x,y,x+6,y+6],fill=ORO,outline=ORO2); d.point((x+2,y+2),LUZ)
guardar(m,4,'MesaCartas','MesaTablero')
# Tablero que se recoge: tres cartas en abanico sobre un tablero
for k in range(4):
    t=Image.new('RGBA',(36,32),(0,0,0,0)); d=ImageDraw.Draw(t)
    for a,x in ((16,3),(-16,19),(0,11)):
        c=Image.new('RGBA',(14,20),VINO); q=ImageDraw.Draw(c); marco(q,14,20,0,NEGRO); marco(q,14,20,1,ORO); q.polygon([(7,6),(10,10),(7,14),(4,10)],fill=(255,150,40,255))
        c=c.rotate(a,expand=True,resample=0); t.alpha_composite(c,(max(0,x-(c.width-14)//2),2 if a==0 else 4))
    d.rectangle([2,23,33,30],fill=(116,66,38,255),outline=NEGRO); d.line([(3,24),(32,24)],fill=(176,112,64,255)); d.rectangle([15,25,20,28],fill=ORO,outline=ORO2)
    bx=[(8,6),(27,8),(17,3),None][k]
    if bx: d.line([(bx[0]-2,bx[1]),(bx[0]+2,bx[1])],fill=LUZ); d.line([(bx[0],bx[1]-2),(bx[0],bx[1]+2)],fill=LUZ)
    guardar(t,2,'MesaCartas',f'TableroCartas_{k}')
# Aviso del bestiario: libro abierto con la huella del gato
a=Image.new('RGBA',(30,26),(0,0,0,0)); d=ImageDraw.Draw(a)
d.rectangle([1,5,28,24],fill=NEGRO); d.rectangle([2,6,27,23],fill=(110,44,132,255))
for x0,x1 in ((3,14),(15,26)): d.rectangle([x0,3,x1,21],fill=(248,232,192,255),outline=NEGRO)
d.line([(14,4),(14,22)],fill=(170,136,96,255)); d.line([(15,4),(15,22)],fill=(170,136,96,255))
for y in (7,10,13,16): d.line([(18,y),(24 if y!=16 else 21,y)],fill=(170,136,96,255))
for x,y in ((5,9),(7,7),(9,7),(11,9)): d.rectangle([x,y,x+1,y+1],fill=(214,72,40,255))
d.rectangle([6,12,11,15],fill=(214,72,40,255)); d.rectangle([7,11,10,16],fill=(214,72,40,255))
d.line([(26,0),(26,4)],fill=ORO); d.line([(24,2),(28,2)],fill=ORO); d.point((26,2),LUZ)
guardar(a,3,'Avisos','Aviso_Bestiario')
