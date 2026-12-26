import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from dasar import *
mulai(); a=satukan([kotak('d',-3,3,4,10,0,3,'cat_putih'),kotak('k',-3,3,2.5,4,2.4,2.6,'cat_abu',.01),prisma('a',[(-3,3),(0,5),(3,3)],4,10,'atap_merah')],'L0'); panggang(a,'uji-L0',512,(-6,6),64); foto('uji',(5,-8,3),(0,5,2),30,(600,450),16); ekspor('uji',[a])
