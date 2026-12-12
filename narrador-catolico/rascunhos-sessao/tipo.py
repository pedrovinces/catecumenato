import re,sys
base="/home/user/catecumenato/narrador-catolico/src/"
files=["filme/Sobreposicoes.tsx","filme/Filme.tsx","filme/GraficosEp02.tsx","filme/GraficosEp03.tsx","filme/GraficosEp04.tsx","components/motor/Legenda.tsx","components/motor/SeloDeBloco.tsx","components/motor/TextoTela.tsx"]
pat={"fam":r'fontFamily[=:]\s*\{?([A-Z]+)',"size":r'fontSize[=:]\s*\{?([^,}\n]+?)(?:,|\}|$)',"w":r'fontWeight[=:]\s*\{?"?(\d+)',"ls":r'letterSpacing[=:]\s*\{?"?([0-9.]+(?:em)?)',"lh":r'lineHeight:\s*([0-9.]+)'}
for f in files:
    print("==",f)
    lines=open(base+f).read().split("\n")
    # multi-line style objects: accumulate attributes per style block start line
    for i,l in enumerate(lines,1):
        found={k:re.findall(p,l) for k,p in pat.items()}
        if any(found.values()):
            print(i, " | ".join(f"{k}={','.join(v)}" for k,v in found.items() if v))
