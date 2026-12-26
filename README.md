# 🎬 Biblioteca de Filmes

Uma biblioteca interativa com **101 filmes**: as indicações que a Marcelle mandou no chat do Instagram (a maioria acompanhada do texto "filme") junto com os filmes que estavam nos salvos. Tudo reunido num site estático de um arquivo só — sem servidor, sem dependências, funciona offline.

## O que dá pra fazer

- **Buscar** por título, gênero, onde assistir ou autor do post
- **Filtrar** por fonte (💬 Marcelle no chat / 🔖 salvos / ambos / ✏️ manuais), gênero, onde assistir e status
- **＋ Adicionar filme** manualmente (título, ano, gênero, onde assistir, link e anotação), com edição e exclusão — filmes manuais ganham o selo **✏️ Manual** e participam de busca, filtros, contadores e sorteio
- **Ordenar** por mais recentes, título A–Z ou ano
- Marcar **🍿 Quero assistir** / **✅ Já assisti**, avaliar com **estrelas** e deixar **anotações**
- **🎲 Sortear um filme** entre os não assistidos (respeitando os filtros ativos) — pra decidir a noite de cinema sem discussão
- Tocar num filme pra ver detalhes, notas e o link do post original no Instagram
- Seção **"Para revisar"** com 4 itens sem título identificável e o aviso de cobertura parcial (chat lido de 23/06/2025 a 26/12/2026; salvos: 534 de 671 itens entregues pelo Instagram)

## Como publicar no GitHub Pages

1. Suba estes arquivos para um repositório no GitHub (branch `main`).
2. No repositório, vá em **Settings → Pages**.
3. Em **Build and deployment → Source**, escolha **Deploy from a branch**.
4. Selecione a branch **`main`** e a pasta **`/ (root)`**, e clique em **Save**.
5. Em alguns minutos o site fica no ar em `https://<seu-usuario>.github.io/<nome-do-repo>/`.

O site inteiro é o `index.html` (HTML + CSS + JS inline, dados embutidos). O `build.py` é só o gerador usado para montar esse arquivo a partir dos dados coletados — ele não é necessário para o site funcionar, mas pode ficar no repositório para regenerar a página no futuro (`python3 build.py`, esperando um `movies.json` na pasta acima).

## ⚠️ Privacidade — leia antes de publicar

- Se o repositório e/ou o GitHub Pages forem **públicos**, **qualquer pessoa** poderá ver a lista de filmes, os links dos posts do Instagram e as anotações embutidas na página. Pense se você quer isso antes de publicar; se não quiser, mantenha o repositório privado (nesse caso, o GitHub Pages pode exigir plano pago e a página publicada continua acessível a quem tiver o link, dependendo do plano).
- A página **não contém nenhuma mensagem privada** nem legendas copiadas: só títulos de filmes, ano/gênero/onde assistir quando constavam do post, autores dos posts, datas, links do Instagram e resumos curtos.
- Mesmo assim, é uma lista que nasceu de uma conversa privada do casal — vale combinar com a Marcelle antes de deixar pública. 💛

## Filmes manuais, status, estrelas e anotações

Os filmes que você adiciona pelo botão **＋ Adicionar filme**, assim como suas marcações ("quero assistir" / "já assisti"), avaliações e anotações, ficam salvos **apenas no `localStorage` do navegador** onde você usa o site. Isso significa que:

- Elas **não sincronizam** entre aparelhos (celular × computador) nem entre pessoas (você × Marcelle) — cada navegador tem a sua própria cópia.
- Limpar os dados do navegador apaga as marcações **e os filmes adicionados manualmente**.
- Ninguém mais vê seus filmes manuais nem suas anotações, mesmo com o site público — eles nunca saem do seu aparelho. Ou seja: um filme que você adicionar no seu celular **não aparece** no aparelho da Marcelle (e vice-versa).
