# Suara narator, kloning lokal. HANYA suara sendiri atau yang pemiliknya memberi izin. Taruh acuan di promo/acuan/<nama>.wav, jalankan dengan lingkungan Python berisi omnivoice, transformers, torch:
#   python promo/narasi.py <folder kerja> [ref=acuan] [jumlah take=4] [nomor kalimat,...]
# Tiap take dinilai mesin transkrip (cocok), nada (f0) dan ketegangan (tekan). Take terpilih dilewatkan Seed-VC (seed-vc/inference.py, target acuan yang sama) lalu disimpan ke promo/narasi/NN.wav. suara.py membaca promo/narasi/ dan waktu mulai di NASKAH.
# Gaya bercerita santai: acuan acuan (nada rendah, tidak tegang), bukan c2 bawaan yang terdengar berteriak.
import os, sys, re, json, difflib, shutil
from pathlib import Path
NASKAH = [  # (bidikan, waktu lokal mulai, batas detik, ucapan)
    ('t', -4.7, 5.6, 'Coba lihat dari atas sini... cuma awan, sama pepohonan.'),
    ('a', 1.75, 2.6, 'Nah... kita turun, ya.'),
    ('r', .5, 4.3, 'Semua rumah itu, awalnya ya cuma tanah.'),
    ('b', 6.2, 6.4, 'Pondasinya batu belah, dindingnya naik, terus atapnya dipasang.'),
    # taman tumbuh (22.5-25.4) sengaja tanpa suara: jeda napas
    ('s', 2.9, 3.8, 'Dari satu rumah, jadi banyak tetangga.'),
    ('k', .1, 4.6, 'Ini dia, Perumahan Contoh, di Kecamatan, Kabupaten.'),
    ('d', 17.35, 5.85, 'Anak-anak bisa main di luar, ketemu tetangga, ya saling sapa.'),
    ('g', 23.4, 4.05, 'Pulang ke rumah, sudah ada yang menunggu.'),
    ('h', 27.7, 5.9, 'Kalau mau lihat-lihat dulu, ngobrol saja sama NamaKontak... Monggo.'),
]
if __name__ == '__main__':
    os.environ['HF_HUB_OFFLINE'] = '1'
    import numpy as np, torch, soundfile as sf
    from transformers import pipeline
    kerja = Path(sys.argv[1]); acuan = sys.argv[2] if len(sys.argv) > 2 else 'acuan'; take = int(sys.argv[3]) if len(sys.argv) > 3 else 4
    nomor = [int(i) for i in sys.argv[4].split(',')] if len(sys.argv) > 4 else range(1, len(NASKAH) + 1)
    kerja.mkdir(parents=True, exist_ok=True); ref = kerja / f'{acuan}.wav'; shutil.copy(f'promo/acuan/{acuan}.wav', ref)
    def telinga(): return pipeline('automatic-speech-recognition', model='openai/whisper-large-v3-turbo', device='cuda:0', dtype=torch.float16)
    def dengar(a, f): x, sr = sf.read(f); return a({'raw': x.astype('float32'), 'sampling_rate': sr}, generate_kwargs={'language': 'id', 'num_beams': 1})['text'].strip()
    cache = ref.with_suffix('.txt')
    if not cache.exists(): a = telinga(); cache.write_text(dengar(a, ref), encoding='utf-8'); del a; torch.cuda.empty_cache()
    print('acuan:', cache.read_text(encoding='utf-8'), flush=True)
    from omnivoice import OmniVoice
    m = OmniVoice.from_pretrained('k2-fsa/OmniVoice', device_map='cuda:0', dtype=torch.float16)
    for i in nomor:
        for k in range(take):
            torch.manual_seed(100 * i + k); a = m.generate(text=NASKAH[i - 1][3], ref_audio=str(ref), ref_text=cache.read_text(encoding='utf-8'), language='id', speed=[1., .94, 1.06][k % 3], guidance_scale=2.)[0]
            sf.write(kerja / f'{acuan}-{i:02d}-{k}.wav', a, 24000)
    del m; torch.cuda.empty_cache(); A = telinga()
    def ukur(f):
        x, sr = sf.read(f); w = 1024; F, P = [], []
        for j in range(0, len(x) - w, 360):
            s = x[j:j + w] * np.hanning(w); S = np.abs(np.fft.rfft(s, 4096)) ** 2; c = np.fft.irfft(S); c /= c[0] + 1e-12; lo = sr // 400; k = np.argmax(c[lo:sr // 80]) + lo
            if c[k] > .45 and np.sqrt((s ** 2).mean()) > .004: fr = np.fft.rfftfreq(4096, 1 / sr); F.append(sr / k); P.append(10 * np.log10(S[(fr > 1000) & (fr < 4000)].sum() / S[(fr > 80) & (fr < 1000)].sum()))
        return len(x) / sr, float(np.median(F)), float(np.percentile(F, 90)), float(np.median(P))
    rapi = lambda s: re.sub(r'[^a-z ]', ' ', s.lower()).split(); hasil = {}
    for i in nomor:
        for k in range(take):
            f = kerja / f'{acuan}-{i:02d}-{k}.wav'; d, f0, p90, tekan = ukur(f); t = dengar(A, f); cocok = difflib.SequenceMatcher(None, rapi(NASKAH[i - 1][3]), rapi(t)).ratio()
            hasil[f.name] = dict(cocok=round(cocok, 2), detik=round(d, 2), f0=round(f0), p90=round(p90), tekan=round(tekan, 1), dengar=t); print(f.name, hasil[f.name], flush=True)
    (kerja / f'nilai-{acuan}.json').write_text(json.dumps(hasil, ensure_ascii=False, indent=1), encoding='utf-8')
