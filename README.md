# site-laboratorio

Site do Laboratório Palma Sola (migração do Bubble). HTML, CSS e JS puros, sem build.

- `index.html`: página inicial (topo fixo, unidades, exames e pacotes, orçamento, resultado on-line).
- `conteudo.json`: unidades e promoções. Hoje são dados de exemplo; depois virão do Postgres por um webhook do n8n, e este arquivo fica como cópia de segurança.
- `img/`: fotos das unidades e artes das promoções (campo `foto` / `imagem` no conteúdo).
- `_headers`: cache da Cloudflare Pages (sempre confere a versão nova).

Publicação: Cloudflare Pages, branch `main`, sem comando de build, diretório de saída vazio.
Toda publicação troca `VERSAO` no `index.html`.

## Fotos do carrossel (destaque da página inicial)
1. Coloque a foto em `img/` (de preferência .webp ou .jpg, até 1600 px de largura).
2. Em `conteudo.json`, na lista `carrossel`, preencha `foto` com o nome do arquivo e `legenda` com o texto curto.
3. Para tirar uma foto do ar sem apagar: `"ativo": false`.
