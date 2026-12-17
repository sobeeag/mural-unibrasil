"""Gera data.json do Mural de eventos a partir da pasta do Google Drive.

Cada subpasta direta da PASTA_RAIZ vira um evento; as imagens e vídeos dentro
dela (incluindo subpastas internas) viram as mídias do evento.

Data e local do evento:
  - pelo nome da pasta, opcionalmente: "2026-12-24 Natal" ou "24-12-2026 Natal"
  - ou pelo arquivo eventos.json (tem prioridade), por exemplo:
      {"Natal": {"data": "2026-12-24", "local": "Shopping"}}

Requer a variável de ambiente GOOGLE_API_KEY (chave com a Drive API ativada).
A pasta precisa estar compartilhada como "qualquer pessoa com o link".
"""
import json
import os
import re
import sys
import urllib.parse
import urllib.request
from datetime import datetime, timezone

PASTA_RAIZ = os.environ.get("PASTA_RAIZ", "1OBtWlcDEskr48YeT8-9WMYg-Wvb9ZUN7")
API = "https://www.googleapis.com/drive/v3/files"
PASTA = "application/vnd.google-apps.folder"


def listar(q):
    chave = os.environ.get("GOOGLE_API_KEY")
    if not chave:
        sys.exit("Faltou a variável GOOGLE_API_KEY (cadastre como secret no repositório).")
    itens, token = [], None
    while True:
        params = {
            "q": q,
            "key": chave,
            "pageSize": "1000",
            "fields": "nextPageToken,files(id,name,mimeType,createdTime,size,imageMediaMetadata(time))",
            "orderBy": "createdTime",
            "supportsAllDrives": "true",
            "includeItemsFromAllDrives": "true",
        }
        if token:
            params["pageToken"] = token
        with urllib.request.urlopen(API + "?" + urllib.parse.urlencode(params), timeout=60) as r:
            dados = json.load(r)
        itens += dados.get("files", [])
        token = dados.get("nextPageToken")
        if not token:
            return itens


def filhos(pasta_id):
    return listar(f"'{pasta_id}' in parents and trashed=false")


def midias_da_pasta(pasta_id):
    out = []
    for f in filhos(pasta_id):
        mt = f.get("mimeType", "")
        if mt == PASTA:
            out += midias_da_pasta(f["id"])
        elif mt.startswith("image/") or mt.startswith("video/"):
            out.append(f)
    return out


def data_do_nome(nome):
    m = re.match(r"^\s*(\d{4})-(\d{2})-(\d{2})[\s\-_–]+(.+)$", nome)
    if m:
        return f"{m[1]}-{m[2]}-{m[3]}", m[4].strip()
    m = re.match(r"^\s*(\d{2})[-/.](\d{2})[-/.](\d{4})[\s\-_–]+(.+)$", nome)
    if m:
        return f"{m[3]}-{m[2]}-{m[1]}", m[4].strip()
    return "", nome.strip()


def main():
    extras = {}
    if os.path.exists("eventos.json"):
        with open("eventos.json", encoding="utf-8") as fh:
            extras = json.load(fh)

    eventos = []
    for p in sorted(filhos(PASTA_RAIZ), key=lambda x: x["name"].lower()):
        if p.get("mimeType") != PASTA:
            continue
        data, nome = data_do_nome(p["name"])
        ex = extras.get(p["name"]) or extras.get(nome) or {}
        midias = []
        for f in midias_da_pasta(p["id"]):
            video = f["mimeType"].startswith("video/")
            midias.append({
                "id": f["id"],
                "tipo": "video" if video else "imagem",
                "nome": f["name"],
                "criado": f.get("createdTime", ""),
            })
        midias.sort(key=lambda m: m["criado"])
        eventos.append({
            "id": p["id"],
            "nome": ex.get("nome") or nome,
            "data": ex.get("data") or data,
            "local": ex.get("local") or "",
            "drive": f"https://drive.google.com/drive/folders/{p['id']}",
            "midias": midias,
        })
        print(f"{nome}: {len(midias)} mídia(s)")

    saida = {
        "atualizado": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "pasta": f"https://drive.google.com/drive/folders/{PASTA_RAIZ}",
        "eventos": eventos,
    }
    novo = json.dumps(saida, ensure_ascii=False, indent=1)
    # Só regrava se os eventos mudaram (evita commit a cada execução)
    if os.path.exists("data.json"):
        with open("data.json", encoding="utf-8") as fh:
            try:
                antigo = json.load(fh)
                if antigo.get("eventos") == eventos:
                    print("Sem mudanças.")
                    return
            except json.JSONDecodeError:
                pass
    with open("data.json", "w", encoding="utf-8") as fh:
        fh.write(novo)
    print(f"data.json atualizado: {len(eventos)} evento(s).")


if __name__ == "__main__":
    main()
