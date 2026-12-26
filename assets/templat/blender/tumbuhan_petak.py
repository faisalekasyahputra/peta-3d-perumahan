# Letak petak atlas daun, dalam sel 256 px pada kisi 8x8 (x, y dari kiri atas, lebar, tinggi). Pangkal ranting di tengah bawah petak.
# Kotak ketat yang dipakai model dihitung tumbuhan_tekstur.py ke hasil/kotak-daun.json.
PETAK={n:{'sel':s} for n,s in {
 'jati-1':(0,0,3,3),'jati-2':(3,0,3,3),'kelapa':(6,0,2,6),'kecil-1':(0,3,3,3),'kecil-2':(3,3,3,3),
 'cemara':(0,6,2,2),'semak':(2,6,2,2),'rumput':(4,6,2,2),'bunga-1':(6,6,1,2),'bunga-2':(7,6,1,2)}.items()}
