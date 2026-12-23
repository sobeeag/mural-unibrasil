# Mural de eventos · UniBrasil

Página pública (GitHub Pages) com as fotos e vídeos de cada evento.
O conteúdo vem da pasta do Google Drive **UNIBRASIL › Mural de eventos**:
cada subpasta é um evento, e tudo o que entra nela aparece no mural.

- `index.html`: a página (lê o `data.json`)
- `gerar_mural.py`: lê o Drive e gera o `data.json`
- `.github/workflows/dashboard.yml`: roda o gerador às 7h, 12h, 17h e 22h (Brasília)
- `eventos.json`: data e local de cada evento (opcional)
- `logo.png`: coloque a logo aqui (opcional; sem ela aparece "sobé" escrito)

## Como o mural se atualiza

Todo dia às 17h47 (Brasília), a sincronização do Claude lê a pasta do Drive
pelo conector e roda `montar_data.py`, que regrava o `data.json` e faz o push.
Não precisa de chave de API.

## Alternativa: atualização pelo próprio GitHub (opcional)

1. **Chave do Google**: no Google Cloud Console, ative a *Google Drive API*
   e crie uma *chave de API* (Credenciais › Criar credenciais › Chave de API).
   Restrinja a chave à Drive API.
2. **Secret no GitHub**: no repositório, Settings › Secrets and variables › Actions ›
   New repository secret, nome `GOOGLE_API_KEY`, valor = a chave.
3. **Pages**: Settings › Pages › Source: *Deploy from a branch*, branch `main`, pasta `/ (root)`.
4. **Primeira atualização**: aba Actions › "Atualizar mural" › *Run workflow*.

O link fica em `https://<conta>.github.io/<repositório>/`.

## Dia a dia

- Subir fotos/vídeos: direto na subpasta do evento no Drive.
- Novo evento: criar uma subpasta nova. Para já levar a data no nome:
  `2027-01-15 Verão Maior` (ou `15-01-2027 Verão Maior`).
- Data e local de um evento existente: editar o `eventos.json`, por exemplo
  `"Natal": {"data": "2026-12-24", "local": "Shopping"}`.
- A pasta do Drive precisa continuar compartilhada como "qualquer pessoa com o link",
  senão as imagens não carregam no mural.
