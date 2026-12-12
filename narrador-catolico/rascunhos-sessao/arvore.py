import sys, json
sys.path.insert(0, "/home/user/catecumenato/narrador-catolico/scripts")
import drive_enviar as d
tk = d.token()
PASTA = d.PASTA_MIME
saida = []
def filhos(pid):
    out, page = [], None
    while True:
        import urllib.parse
        q = {"q": f"'{pid}' in parents and trashed = false", "fields": "nextPageToken,files(id,name,mimeType,size,modifiedTime)", "pageSize": 1000,
             "supportsAllDrives": "true", "includeItemsFromAllDrives": "true"}
        if page: q["pageToken"] = page
        r = d.chamar("GET", f"{d.API}/files?" + urllib.parse.urlencode(q), tk)[2]
        out += r["files"]; page = r.get("nextPageToken")
        if not page: return out
def andar(pid, caminho, nivel):
    for x in sorted(filhos(pid), key=lambda x: (x["mimeType"] != PASTA, x["name"])):
        c = caminho + "/" + x["name"]
        if x["mimeType"] == PASTA:
            saida.append({"tipo": "pasta", "id": x["id"], "caminho": c, "pai": pid})
            if nivel < 3 and x["name"] not in ("Imagens (Canva)", "Clipes (fal.ai)", "Áudio bruto"):
                andar(x["id"], c, nivel + 1)
        else:
            saida.append({"tipo": "arq", "id": x["id"], "caminho": c, "pai": pid, "mb": round(int(x.get("size", 0)) / 1e6, 1), "mod": x["modifiedTime"][:16]})
andar(d.RAIZ_DRIVE, "", 0)
json.dump(saida, open(sys.argv[1], "w"), ensure_ascii=False, indent=1)
for s in saida:
    print(("[P] " if s["tipo"] == "pasta" else "    ") + s["caminho"] + ("" if s["tipo"] == "pasta" else f"  ({s['mb']} MB)"))
