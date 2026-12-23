"""Monta o data.json a partir de uma listagem do Drive já salva em arquivo.

Usado pela sincronização do Claude (que lê o Drive pelo conector, sem chave
de API). Uso:

    python montar_data.py listagem1.json [listagem2.json ...]

Cada arquivo pode ser o resultado bruto do search_files do conector Google
Drive (lista de blocos {"type":"text","text":"{...}"} ou um objeto com
"files"). A listagem precisa cobrir tudo dentro da pasta raiz
("'<PASTA_RAIZ>' in ancestors"), incluindo as subpastas.
"""
import json
import os
import sys

from gerar_mural import PASTA, PASTA_RAIZ, data_do_nome


def ler_arquivos(caminho):
    with open(caminho, encoding="utf-8") as fh:
        bruto = json.load(fh)
    blocos = bruto if isinstance(bruto, list) else [bruto]
    out = []
    for b in blocos:
        if isinstance(b, dict) and "text" in b:
            try:
                b = json.loads(b["text"])
            except json.JSONDecodeError:
                continue
        if isinstance(b, dict):
            out += b.get("files", [])
    return out


def main(caminhos):
    itens = {}
    for c in caminhos:
        for f in ler_arquivos(c):
            if not f.get("trashed"):
                itens[f["id"]] = f

    def evento_de(f):
        # sobe pela árvore até achar a subpasta direta da raiz
        atual, vistos = f, set()
        while atual and atual["id"] not in vistos:
            vistos.add(atual["id"])
            pai = atual.get("parentId")
            if pai == PASTA_RAIZ:
                return atual["id"] if atual.get("mimeType") == PASTA else None
            atual = itens.get(pai)
        return None

    extras = {}
    if os.path.exists("eventos.json"):
        with open("eventos.json", encoding="utf-8") as fh:
            extras = json.load(fh)

    pastas = sorted(
        (f for f in itens.values() if f.get("mimeType") == PASTA and f.get("parentId") == PASTA_RAIZ),
        key=lambda p: (p.get("title") or p.get("name") or "").lower(),
    )
    midias = {p["id"]: [] for p in pastas}
    for f in itens.values():
        mt = f.get("mimeType", "")
        if not (mt.startswith("image/") or mt.startswith("video/")):
            continue
        ev = evento_de(f)
        if ev in midias:
            midias[ev].append({
                "id": f["id"],
                "tipo": "video" if mt.startswith("video/") else "imagem",
                "nome": f.get("title") or f.get("name") or "",
                "criado": f.get("createdTime", ""),
            })

    eventos = []
    for p in pastas:
        titulo = p.get("title") or p.get("name") or ""
        data, nome = data_do_nome(titulo)
        ex = extras.get(titulo) or extras.get(nome) or {}
        ms = sorted(midias[p["id"]], key=lambda m: m["criado"])
        eventos.append({
            "id": p["id"],
            "nome": ex.get("nome") or nome,
            "data": ex.get("data") or data,
            "local": ex.get("local") or "",
            "drive": f"https://drive.google.com/drive/folders/{p['id']}",
            "midias": ms,
        })
        print(f"{nome}: {len(ms)} mídia(s)")

    if os.path.exists("data.json"):
        with open("data.json", encoding="utf-8") as fh:
            try:
                if json.load(fh).get("eventos") == eventos:
                    print("Sem mudanças.")
                    return
            except json.JSONDecodeError:
                pass

    from datetime import datetime, timezone
    saida = {
        "atualizado": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "pasta": f"https://drive.google.com/drive/folders/{PASTA_RAIZ}",
        "eventos": eventos,
    }
    with open("data.json", "w", encoding="utf-8") as fh:
        json.dump(saida, fh, ensure_ascii=False, indent=1)
    print(f"data.json atualizado: {len(eventos)} evento(s).")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    main(sys.argv[1:])
