"""Word times for every sung line, from the owner's .lrc and the separated voice -> 数据/chars.json (times only, no text)."""
import re, json, subprocess, os, sys
L = [(int(m[1])*60+float(m[2]), m[3].strip()) for m in re.finditer(r'\[(\d+):([\d.]+)\](.*)', open('素材/song.lrc', encoding='utf8').read())]; L = [x for x in L if x[0] > 35]
al = os.path.abspath(os.path.join(os.path.dirname(__file__), '../../../6-前程似锦MV/tools/mv-director/scripts/align.py')); os.makedirs('数据/align', exist_ok=True); out = []
cuts = [0, 8, 16, 24]
for a, b in zip(cuts, cuts[1:]):
    p = L[a:b]; tx = f'数据/align/{a}.txt'; js = f'数据/align/{a}.json'; open(tx, 'w', encoding='utf8').write('\n'.join(x[1] for x in p) + '\n')
    st = p[0][0] - 1.5; en = (L[b][0] - .3) if b < len(L) else 262
    env = dict(os.environ, PYTHONUTF8='1', HF_HUB_OFFLINE='1', HF_HUB_DISABLE_PROGRESS_BARS='1')
    r = subprocess.run([sys.executable, al, '--audio', '数据/stems/htdemucs/song/vocals.wav', '--text', tx, '--out', js, '--start', str(st), '--end', str(en)], capture_output=True, text=True, encoding='utf8', env=env)
    if r.returncode: print(r.stdout[-300:], r.stderr[-800:]); sys.exit(1)
    at = {}
    for it in json.load(open(js, encoding='utf8'))['items']:
        ss = it['srcs']; sp = (it['end'] - it['start']) / max(1, len(ss))
        for q, o in enumerate(ss): at[o] = (it['start'] + q*sp, it['start'] + (q+1)*sp)
    pos = 0
    for t, s in p: out.append([at.get(pos+i) for i, c in enumerate(s) if not c.isspace()]); pos += len(s) + 1
json.dump(out, open('数据/chars.json', 'w'))
for i, ((t, s), c) in enumerate(zip(L, out)): print(i+1, 'lrc %.2f' % t, 'first %.2f last %.2f-%.2f' % (c[0][0], *c[-1]), 'missing', sum(x is None for x in c), 'n', len(c))
