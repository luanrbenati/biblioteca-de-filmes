# 🎬 Biblioteca de Filmes

Uma biblioteca interativa com **101 filmes**: as indicações que a Marcelle mandou no chat do Instagram (a maioria acompanhada do texto "filme") junto com os filmes que estavam nos salvos. Tudo reunido num site estático de um arquivo só — sem servidor e sem dependências. As **capas dos filmes** (97 dos 101) são carregadas da internet; sem conexão ou se uma capa falhar, o card mostra um visual tipográfico no lugar.

## O que dá pra fazer

- **Buscar** por título, gênero, onde assistir ou autor do post
- **Filtrar** por fonte (💬 Marcelle no chat / 🔖 salvos / ambos / ✏️ manuais), gênero, onde assistir e status
- **＋ Adicionar filme** manualmente (título, ano, gênero, onde assistir, link, URL da capa e anotação), com edição e exclusão — filmes manuais ganham o selo **✏️ Manual** e participam de busca, filtros, contadores e sorteio
- **Ordenar** por mais recentes, título A–Z ou ano
- Marcar **🍿 Quero assistir** / **✅ Já assisti**, avaliar com **estrelas** e deixar **anotações**
- **🎲 Sortear um filme** entre os não assistidos (respeitando os filtros ativos) — pra decidir a noite de cinema sem discussão
- **🔗 Compartilhar marcações**: gera um link com seu status/estrelas/anotações e filmes manuais codificados na URL (`#dados=…`) para enviar a outra pessoa ou aparelho; quem abre escolhe **mesclar** (união; em conflito vale o importado) ou **substituir**. Também dá para **exportar/importar um JSON** com as marcações
- Tocar num filme pra ver detalhes, notas e o link do post original no Instagram
- **Capas nos cards e nos detalhes** (proporção de pôster 2:3), com fallback elegante quando não há capa

## Como publicar no GitHub Pages

1. Suba estes arquivos para um repositório no GitHub (branch `main`).
2. No repositório, vá em **Settings → Pages**.
3. Em **Build and deployment → Source**, escolha **Deploy from a branch**.
4. Selecione a branch **`main`** e a pasta **`/ (root)`**, e clique em **Save**.
5. Em alguns minutos o site fica no ar em `https://<seu-usuario>.github.io/<nome-do-repo>/`.

O site inteiro é o `index.html` (HTML + CSS + JS inline, dados embutidos). O `build.py` é só o gerador usado para montar esse arquivo a partir dos dados coletados — ele não é necessário para o site funcionar, mas pode ficar no repositório para regenerar a página no futuro (`python3 build.py`, esperando `movies.json` e `posters.json` na pasta acima).

## ⚠️ Privacidade — leia antes de publicar

- Se o repositório e/ou o GitHub Pages forem **públicos**, **qualquer pessoa** poderá ver a lista de filmes, os links dos posts do Instagram e as anotações embutidas na página. Pense se você quer isso antes de publicar; se não quiser, mantenha o repositório privado (nesse caso, o GitHub Pages pode exigir plano pago e a página publicada continua acessível a quem tiver o link, dependendo do plano).
- A página **não contém nenhuma mensagem privada** nem legendas copiadas: só títulos de filmes, ano/gênero/onde assistir quando constavam do post, autores dos posts, datas, links do Instagram e resumos curtos.
- Mesmo assim, é uma lista que nasceu de uma conversa privada do casal — vale combinar com a Marcelle antes de deixar pública. 💛

## Filmes manuais, status, estrelas e anotações

Os filmes que você adiciona pelo botão **＋ Adicionar filme**, assim como suas marcações ("quero assistir" / "já assisti"), avaliações e anotações, ficam salvos **apenas no `localStorage` do navegador** onde você usa o site. Isso significa que:

- Elas **não sincronizam sozinhas** entre aparelhos (celular × computador) nem entre pessoas (você × Marcelle) — cada navegador tem a sua própria cópia.
- Para levar suas marcações a outro aparelho/pessoa, use o botão **🔗 Compartilhar marcações**: ele gera um link do próprio site com as marcações codificadas no hash da URL (`#dados=…`), pronto para copiar ou compartilhar. Quem abrir o link pode **mesclar** com as marcações dela (união; em conflito, vale a importada) ou **substituir** as dela. Se o link ficar grande demais (muitas anotações/manuais), o app avisa e sugere **Exportar JSON** e enviar o arquivo — a outra pessoa importa pelo mesmo botão.
- Limpar os dados do navegador apaga as marcações **e os filmes adicionados manualmente** (exportar o JSON serve como backup).
- Ninguém mais vê seus filmes manuais nem suas anotações, mesmo com o site público — eles só saem do seu aparelho se você enviar o link/arquivo de compartilhamento. Ou seja: um filme que você adicionar no seu celular **não aparece** no aparelho da Marcelle até você compartilhar.
