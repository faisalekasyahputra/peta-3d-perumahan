# Benda taman, jalan dan perabot yang masuk ke bidang rumah. python alat/cek-tumpuk.py  (harus berakhir LULUS)
import json,math,sys
t=json.load(open('web/aset/tata.json',encoding='utf8')); UK={'azalea':(3.0,11.),'amarilis':(2.9,13.)}; salah=[]
def lokal(h,x,y): dx,dy=x-h['x'],y-h['y']; c,s=math.cos(h['r']),math.sin(h['r']); return dx*c+dy*s,-dx*s+dy*c
def dalam(p,P):
    d=False; x,y=p
    for (a,b),(c,e) in zip(P,P[1:]+P[:1]):
        if (b>y)!=(e>y) and x<(c-a)*(y-b)/(e-b)+a: d=not d
    return d
for h in t['rumah']:
    a,l=UK[h['t']]; nm=f"{h['t']} {h['blok']} no {h['no']}"; c,s=math.cos(h['r']),math.sin(h['r'])
    for i,P in enumerate(t['hijau']): # titik contoh tiap 10 cm, 7 cm dari tepi
        X=[p[0] for p in P]; Y=[p[1] for p in P]
        if min(X)-15>h['x'] or max(X)+15<h['x'] or min(Y)-15>h['y'] or max(Y)+15<h['y']: continue
        n=0; u=-a+.07
        while u<a-.07:
            v=.07
            while v<l-.07: n+=dalam((h['x']+u*c-v*s,h['y']+u*s+v*c),P); v+=.1
            u+=.1
        if n: salah.append(f'taman {i} masuk {n/100:.1f} m2 ke {nm}')
    def titik(j,x,y,r=0):
        u,v=lokal(h,x,y)
        if abs(u)<a+r and -r<v<l+r: salah.append(f'{j} di ({x},{y}) masuk ke {nm}')
    for p in t['perabot']: titik(p[0],p[1],p[2],{'pagar-hidup':.2,'gardu-taman':1.2}.get(p[0],.1) if p[0]!='papan-blok' else 0)
    for p in t['tanaman']: titik(p[0],p[1],p[2],.05)
    for j in ('lampu','tiang'):
        for p in t[j]: titik(j,p['x'],p['y'],.05)
print('\n'.join(salah) or 'LULUS'); sys.exit(bool(salah))
