import json, re, sys
S, raiz = sys.argv[1], sys.argv[2]
tpl = open(f'{S}/storyboard.tpl.html', encoding='utf-8').read()
ft = json.load(open(f'{S}/ft.json'))
def bloco(p):
    t = open(p, encoding='utf-8').read()
    m = re.search(r'```\n(.*?)\n```', t, re.S)
    s = m.group(1)
    assert '`' not in s and '${' not in s
    return s
r3 = bloco(f'{raiz}/docs/ep03-roteiro.md'); r4 = bloco(f'{raiz}/docs/ep04-roteiro.md')
# imagens do elenco (cartões)
for k, v in ft.items():
    tpl = tpl.replace(f'__{k}__', v)
tpl = tpl.replace('__FT__', json.dumps({k: v for k, v in ft.items() if k.startswith('r-') or k == 'marca'}))
tpl = tpl.replace('__R3__', r3).replace('__R4__', r4)
ts3 = json.load(open(f'{raiz}/roteiro/ep03-timestamps.json', encoding='utf-8'))['palavras']
tpl = tpl.replace('__T3__', json.dumps([[round(w['inicio'], 2), round(w['fim'], 2)] for w in ts3]))
ts4 = json.load(open(f'{raiz}/roteiro/ep04-timestamps.json', encoding='utf-8'))['palavras']
tpl = tpl.replace('__T4__', json.dumps([[round(w['inicio'], 2), round(w['fim'], 2)] for w in ts4]))
assert '__' not in re.sub(r'data:image[^"]+', '', tpl).replace('__proto__',''), re.findall(r'__\w+__', tpl)[:5]
open(f'{raiz}/docs/ep03-04-storyboard.html', 'w', encoding='utf-8').write(tpl)
print(len(tpl)//1024, 'KB')
