import sys; from PIL import Image
o, c, *fs = sys.argv[1:]; c = int(c); ims = [Image.open(f).convert('RGB') for f in fs]; w = 1800//c; h = round(w*ims[0].height/ims[0].width); S = Image.new('RGB', (w*c, h*((len(ims)+c-1)//c)))
for i, m in enumerate(ims): S.paste(m.resize((w, h)), (i % c*w, i//c*h))
S.save(o, quality=90)
