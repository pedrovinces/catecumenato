import re, sys, collections, os
base="/home/user/catecumenato/narrador-catolico/src/"
files=["filme/Sobreposicoes.tsx","filme/Filme.tsx","filme/GraficosEp02.tsx","filme/GraficosEp03.tsx","filme/GraficosEp04.tsx"]+["components/motor/"+f for f in sorted(os.listdir(base+"components/motor"))]+["lib/fontes.ts","lib/paleta.ts","lib/tokens.ts","lib/anim.ts"]
tok={}
for line in open(base+"lib/paleta.ts"):
    for m in re.finditer(r'(\w+)\s*[:=]\s*"(#[0-9A-Fa-f]{3,6})"',line):
        tok.setdefault(m.group(2).upper(),[]).append(m.group(1))
hexre=re.compile(r'#[0-9A-Fa-f]{6}\b|#[0-9A-Fa-f]{3}\b')
rgbre=re.compile(r'rgba?\([^)]*\)')
occ=collections.defaultdict(list)
for f in files:
    for i,l in enumerate(open(base+f),1):
        if f=="lib/paleta.ts": continue
        for m in hexre.finditer(l):
            h=m.group(0).upper()
            if len(h)==4: h="#"+"".join(c*2 for c in h[1:])
            occ[h].append(f"{f.split('/')[-1]}:{i}")
        for m in rgbre.finditer(l):
            occ[re.sub(r'\s','',m.group(0))].append(f"{f.split('/')[-1]}:{i}")
for k in sorted(occ, key=lambda k:(-len(occ[k]),k)):
    print(len(occ[k]), k, tok.get(k,""), " ".join(occ[k]))
print("TOKENS",tok)
