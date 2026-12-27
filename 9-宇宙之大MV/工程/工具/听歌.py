import numpy as np, librosa, json, re, sys
y, sr = librosa.load(sys.argv[1], sr=22050)
tempo, b = librosa.beat.beat_track(y=y, sr=sr, units='time', tightness=200)
print('tempo', tempo, 'beats', len(b), 'first', b[:4].round(2), 'median', np.median(np.diff(b)).round(4))
h = 512; r = librosa.feature.rms(y=y, hop_length=h)[0]; S = np.abs(librosa.stft(y, hop_length=h)); f = librosa.fft_frequencies(sr=sr)
bands = dict(low=(20,150), mid=(300,2500), high=(5000,11000)); B = {k: np.sqrt((S[(f>=a)&(f<c)]**2).mean(0)) for k,(a,c) in bands.items()}
on = librosa.onset.onset_strength(y=y, sr=sr, hop_length=h); ft = np.arange(len(r))*h/sr
L = [(int(m[1])*60+float(m[2]), len(m[3].replace(' ',''))) for m in re.finditer(r'\[(\d+):([\d.]+)\](.*)', open(sys.argv[2], encoding='utf8').read())]
L = [x for x in L if x[0] > 35]; print('lines', len(L))
nz = lambda v: v/np.percentile(v, 99)
R = {k: nz(v) for k, v in dict(rms=r, **B).items()}
for t in range(0, int(len(y)/sr), 4):
    m = (ft >= t)&(ft < t+4); ln = [i+1 for i,(s,_) in enumerate(L) if t <= s < t+4]
    print('%3d ' % t, ' '.join('%s %.2f' % (k, v[m].mean()) for k, v in R.items()), '#'*int(R['rms'][m].mean()*30), 'line %s' % ln if ln else '')
np.savez('数据/audio.npz', t=ft, on=nz(on), beats=b, **R); json.dump([s for s,_ in L], open('数据/lines.json', 'w'))
