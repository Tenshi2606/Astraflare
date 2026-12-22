# Menu de Habilidades: sube el mostrador quitando una balda completa de cada estanteria (mismo periodo: 58 px)
# y alarga el frente con sus propias filas lisas. Uso: python editar_tienda_mostrador.py original.png salida.png
import sys
import numpy as np
from PIL import Image

PERIODO, UNION = 58, 113          # alto de una balda; columna donde empieza la estanteria derecha
INI_IZQ, INI_DER = 107, 129       # primera fila de la balda que se quita en cada lado

a = np.array(Image.open(sys.argv[1]).convert('RGBA'))
izq = np.delete(a[:, :UNION], np.s_[INI_IZQ:INI_IZQ + PERIODO], 0)
der = np.delete(a[:, UNION:], np.s_[INI_DER:INI_DER + PERIODO], 0)
frente = np.repeat(a[-1:], PERIODO, 0)
sal = np.concatenate([np.concatenate([izq, der], 1), frente])
assert sal.shape == a.shape and (a[400:] == a[-1]).all(), 'el frente debia ser liso'
Image.fromarray(sal).save(sys.argv[2])
