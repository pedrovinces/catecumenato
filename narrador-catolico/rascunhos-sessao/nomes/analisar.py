import json, numpy as np, librosa, warnings
warnings.filterwarnings("ignore")
NARR="/home/user/catecumenato/narrador-catolico/assets/audio/ep05/narracao.wav"
pal=json.load(open("palavras.json"))
def env(y,sr):
    h=int(sr*0.01); n=len(y)//h
    return 20*np.log10(np.sqrt((y[:n*h].reshape(n,h)**2).mean(1))+1e-9)
def f0(y,sr):
    f,v,_=librosa.pyin(y,fmin=70,fmax=350,sr=sr,frame_length=2048)
    f=f[v]; return (np.median(f), np.percentile(f,10), np.percentile(f,90)) if len(f) else (0,0,0)
def rms_fala(y,sr):
    e=env(y,sr); return np.mean(e[e>-35])
y,sr=librosa.load(NARR,sr=24000)
orig={"f1":(18.27,21.36),"f2":(22.56,24.33),"f3":(104.27,105.82)}
for k,(a,b) in orig.items():
    s=y[int(a*sr):int(b*sr)]
    print(f"ORIGINAL {k}: {b-a:.2f}s  F0 med/p10/p90 = %.0f/%.0f/%.0f  RMS fala {rms_fala(s,sr):.1f} dB" % f0(s,sr))
# trechos nas tomadas: f1 de "aí" ao fim; f2 de "ela" até o fim de "padrinho,"; f3 do início ao fim de "Menino,"
def limites(ws,k):
    t=[w[0].lower().strip(",.:") for w in ws]
    if k=="f1": return ws[t.index("aí")][1], ws[t.index("garfo")][2]
    if k=="f2": return ws[t.index("ela")][1], ws[t.index("padrinho")][2]
    if k=="f3": return ws[0][1], ws[t.index("menino")][2]
res={}
for f,ws in sorted(pal.items()):
    k=f.split("-")[1]
    yt,_=librosa.load(f,sr=24000)
    a,b=limites(ws,k)
    e=env(yt,sr)
    # refina: início = primeiro quadro > -40 dB a partir de a-0.15; fim = último quadro > -40 dB antes da próxima pausa
    i0=max(0,int((a-0.15)*100)); 
    while i0<len(e) and e[i0]<-40: i0+=1
    i1=int(b*100)
    while i1<len(e)-1 and e[i1]>-45: i1+=1
    a2,b2=i0/100,i1/100
    s=yt[int(a2*sr):int(b2*sr)]
    m=f0(s,sr)
    res[f]=(a2,b2)
    # pausa seguinte (quanto silêncio depois)
    j=i1
    while j<len(e) and e[j]<-40: j+=1
    print(f"{f}: trecho {a2:.2f}-{b2:.2f} = {b2-a2:.2f}s (pausa depois {(j-i1)/100:.2f}s)  F0 %.0f/%.0f/%.0f  RMS {rms_fala(s,sr):.1f} dB  pico {20*np.log10(np.abs(yt).max()):.1f} dBFS" % m)
json.dump(res,open("trechos.json","w"))
