from pathlib import Path
import json,numpy as np
L=json.load(open('lum.json')); B=json.load(open('bias.json')); o={}
for k,v in L.items():
    q=np.array(v); p90,p98=np.median(q[:,1]),np.median(q[:,2]); e=(0.42/max(p90,.02))**.72; e=min(e,3.2/max(p98,.05)); o[k]=round(float(e*B.get(k,1)),3)
json.dump(o,open(Path(__file__).resolve().parents[1]/'数据'/'expo.json','w'),indent=0); print(o)
