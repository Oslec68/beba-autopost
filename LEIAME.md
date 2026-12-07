# beba-autopost — 3 Reels por dia no @beba.wellness, grátis

O GitHub gera o vídeo, publica no Instagram pela API oficial e guarda o histórico. Não precisa de PC ligado nem de Metricool.

## Como funciona
1. Às **09:10, 13:10 e 19:10** (horário de Brasília), o GitHub Actions pega o próximo post de `content/posts.json`.
2. Ele renderiza o vídeo de 15 s com HyperFrames (template em `template/`) e uma música gerada na hora, diferente para cada post.
3. O vídeo vai para um link público temporário (GitHub Pages) e é publicado como Reel pela API do Instagram.
4. O post entra em `state/posted.json` e chega um aviso no WhatsApp e/ou Telegram (opcional).
5. Toda segunda-feira o sistema confere se o token ainda funciona e avisa no WhatsApp/Telegram se tiver caído.

Custo: **R$ 0**. Em repositório público, o GitHub Actions é gratuito e sem limite de minutos. O banco tem 42 posts, que dão 14 dias a 3 por dia.

## Instalação (uma vez só, uns 20 minutos)

### 1. Repositório
1. Em github.com, clique em **New repository** e use o nome `beba-autopost`, como **Public**. O GitHub Pages grátis exige repositório público. Os tokens ficam em Secrets e não aparecem para ninguém.
2. Clique em **Add file → Upload files** e arraste **todo o conteúdo** desta pasta, incluindo a pasta `.github`.
3. Vá em **Settings → Pages → Build and deployment → Source: GitHub Actions**.

### 2. Token do Instagram (Meta) — feito em 27/10/2026
A publicação usa a **API do Instagram com login do Facebook**: o `IG_TOKEN` é o **token da Página do Facebook** ligada à @beba.wellness (ID do Instagram `17841441162584913`, já fixo no código).
- Gerado a partir de um token de usuário de **longa duração**, o token da Página **não vence**. Ele só cai se a senha do Facebook mudar, se o app for removido ou se a permissão for revogada.
- Se cair: gere de novo o token da Página no Explorador da Graph API (permissões `instagram_basic`, `instagram_content_publish`, `pages_show_list`, `pages_read_engagement`), troque o token de usuário por um de longa duração e atualize o secret `IG_TOKEN`.

### 3. Secrets do GitHub
Vá em **Settings → Secrets and variables → Actions → New repository secret**:
| Nome | Valor |
|---|---|
| `IG_TOKEN` | o token da Página do passo 2 |
| `WHAPI_TOKEN` | (opcional) token do Whapi, o mesmo do cenário do Make "Claude → WhatsApp (Whapi)" |
| `WHATSAPP_TO` | (opcional) número que recebe os avisos, só dígitos com DDI e DDD (ex.: 5511999998888) |
| `TELEGRAM_BOT_TOKEN` | (opcional) o mesmo bot do Radar Saudável |
| `TELEGRAM_CHAT_ID` | (opcional) o seu chat |

### 4. Teste
1. Vá em **Actions → Publicar Reel @beba.wellness → Run workflow**, com **teste = true**. O vídeo é renderizado e publicado no link, mas não vai para o Instagram.
2. Se der certo, rode de novo com **teste = false**. O primeiro Reel sai na hora.
3. **Ligar o automático:** vá em Settings → Secrets and variables → Actions → aba **Variables** → **New repository variable**, com nome `AUTOPOST_ATIVO` e valor `sim`. A partir daí, os 3 horários rodam sozinhos. Para pausar, troque o valor para `nao`.

## Uso no dia a dia
- **Mais conteúdo:** edite a lista em `scripts/make_bank.py`, rode `python scripts/make_bank.py` e suba o `content/posts.json`.
- **Banco esgotado:** o sistema volta a publicar a partir do post mais antigo e avisa.
- **Pausar:** em Actions → Publicar Reel, clique em **⋯ → Disable workflow**.
- **Publicar um post específico:** use Run workflow com `post_id` preenchido (ex.: `pf028_pessego`).

## Trava contra post duplicado (27/11/2026)
- Os dois workflows de publicação começam por um passo **checar**: nos horários automáticos (agenda do GitHub ou disparo externo com `origem = agenda`) só publica se `AUTOPOST_ATIVO = sim` e se o último post saiu há mais de **2 h** (Reels) ou **10 h** (feed). Assim, dois disparos juntos nunca postam duas vezes.
- Os dois rodam sempre sobre a versão mais recente da `main`, então um disparo que ficou na fila vê o `state/posted.json` já atualizado e pega o vídeo seguinte.
- O botão manual **Run workflow** (com `origem` vazio) continua publicando na hora, sem a trava.

## Carrosséis e posts de imagem (feed)
- Todo dia às **16:10** o workflow **Publicar Carrossel/Post** publica o próximo item de `content/feed.json`, alternando carrossel e post de imagem. Somando com os 3 Reels, são **4 publicações por dia (28 por semana)**.
- O banco tem **18 itens** (9 carrosséis e 9 imagens), o que dá 18 dias. As imagens são geradas na hora (1080x1350) a partir de `scripts/render_feed.py`, com as cores de cada sabor.
- Tipos de slide: `capa`, `produto`, `lista`, `numero`, `vs`, `lineup`, `cta`. Para criar mais, edite `scripts/make_feed_bank.py` e rode `python scripts/make_feed_bank.py`.
- Revisar tudo antes: `python scripts/render_feed.py --todos` gera todas as imagens em `out/feed/`.
- Usa o mesmo interruptor `AUTOPOST_ATIVO` e os mesmos avisos de WhatsApp/Telegram. O histórico fica em `state/posted_feed.json`.

## Regras de conteúdo (já aplicadas no banco)
- As alegações usadas são as do rótulo: 6 g de fibra (24% do VD), zero açúcar, zero caloria, vitaminas do complexo B, 400 ml.
- "Você encontra no OXXO" aparece só em **Morango e Tangerina**.
- Nunca aparece "Distribuidor Oficial". O rodapé é sempre "CP Comercial | WhatsApp (11) 94764-6006".
- **Legenda sem "Quer revender?"** (27/11/2026): revenda é do perfil de empresas, não da @beba.wellness. O revisor barra legenda com essa linha.
- **Cupom** (27/11/2026, posição mudada em 04/12/2026): toda legenda publicada abre com "🎟️ Cupom CPCOMERCIAL50: 50% de desconto na primeira compra por assinatura." (aparece sem clicar em "mais") e ganha "👉 Segue a @beba.wellness" antes das hashtags. O texto fica em `content/cta.json` (para desligar, `"ativo": false`) e é aplicado por `scripts/cta.py` na hora de publicar.
- **OXXO sem cupom** (regra do Celso, 05/12/2026): post que cita o OXXO não leva cupom. Com `"cupom_so_em_ofertas": true` em `content/cta.json`, Reels e carrosséis saem só com "👉 Segue a @beba.wellness" e o cupom aparece só nas artes de oferta (que não citam o OXXO). O revisor barra legenda final com OXXO e cupom juntos.
- **Legenda fixa dos Reels** (pedido do Celso, 07/12/2026): `"legenda_reels"` em `content/cta.json` é a legenda de todo Reel, texto exato dele ("Tá no OXXO!", localizador, 24% de fibra diária, link na bio, WhatsApp, hashtags). `render_next.py` usa ela no lugar da legenda do banco, sem cupom e sem acrescentar nada. Apague o campo para voltar às legendas do banco.

## Formatos dos Reels e capa (01/11/2026)
- Os Reels se alternam entre **5 formatos**: `vs` (Refri comum × Pura Fibra), `quiz` (pergunta com 3 opções), `lineup` (os 4 sabores), `checklist` e `rotina` (o modelo original). O sistema sempre usa o formato que está há mais tempo sem sair, então nunca saem dois vídeos seguidos com a mesma cara. Para fixar um formato num post, coloque `"formato": "quiz"` (por exemplo) nele em `content/posts.json`.
- **Capa:** cada Reel agora sai com capa própria (o quadro em que título, gancho e garrafa já estão na tela), enviada ao Instagram como `cover_url`. Antes o Instagram usava o primeiro quadro do vídeo, que era só o fundo.
- Templates em `template/*.html.tpl`; o momento da capa de cada formato fica em `FORMATOS` no `scripts/render_next.py`.

## Revisor automático e ciclo de feedback (08/11/2026)
Ideias trazidas do timesmkt3 (INEMA), sem chave nova e sem custo.

```mermaid
flowchart LR
  A[Banco de posts] --> B{Revisor do texto}
  B -- reprovado --> X[Pula o post e avisa]
  B -- aprovado --> C[Escolhe formato<br/>rodízio + pesos]
  C --> D[Renderiza o vídeo]
  D --> E{Revisor do vídeo}
  E -- reprovado --> Y[Não publica e avisa a falha]
  E -- aprovado --> F[Publica Reel + Story]
  F --> G[(posted.json)]
  G --> H[Toda segunda: mede views,<br/>curtidas, salvamentos, compart.]
  H --> I[(desempenho.json<br/>pesos por formato)]
  I --> C
  H --> J[Resumo no WhatsApp/Telegram]
```

- **Revisor do texto** (`scripts/revisor.py`): antes de renderizar, barra post com palavra proibida (Distribuidor Oficial, emagrece, detox, cura…), número fora do rótulo (só 6 g, 0 g, 24%, 400 ml), OXXO fora de Morango/Tangerina, legenda com "Quer revender?", título longo demais ou legenda/hashtags acima do limite do Instagram. O post barrado é pulado e o aviso de sucesso diz qual foi. Para revisar o banco inteiro: `python scripts/revisor.py`.
- **Revisor do vídeo**: depois de renderizar, confere duração (10–20 s), áudio e se a capa não saiu vazia. Reprovou, não publica e chega o aviso de falha.
- **Ciclo de feedback** (`scripts/desempenho.py`, workflow **Medir desempenho**, toda segunda 10:37): mede cada Reel e dá nota (views + 2× curtidas/comentários + 5× salvamentos/compartilhamentos). O formato que rende mais volta mais rápido no rodízio (peso entre 0,6 e 1,6; só conta com 3+ Reels do formato). Nenhum formato some e nunca saem dois iguais seguidos. O resumo (top 3, melhor/pior formato e sabor) chega no WhatsApp/Telegram.
- **Permissão:** para medir views, salvamentos e compartilhamentos, o token precisa de `instagram_manage_insights`. Sem ela, o sistema mede só curtidas e comentários e avisa no resumo.

## Carrossel de matéria (19/11/2026)
Formato aprovado pelo Celso: **gancho com a matéria → explicação com a fonte → produto**. Sai 2 vezes por semana, **sábado e domingo às 15h** (a faixa que mais alcança), agendado no Metricool. Nesses dias o Reel das 13:10 não sai, então o total da semana não aumenta.

```mermaid
flowchart LR
  A[Segunda: Radar Saudável + busca de estudos<br/>sobre intestino e fibras] --> B[Escolhe 2 matérias<br/>com médico ou estudo]
  B --> C[content/materias/ID.json<br/>manchete, 3-4 pontos, fonte]
  C --> D[scripts/render_materia.py<br/>3 slides 1080x1350]
  D --> E[Drive + Metricool<br/>sáb e dom 15h]
  E --> F[Segunda seguinte: alcance,<br/>comentários e salvamentos]
  F --> G[(content/materias/historico.json)]
  G --> B
```

- **Slide 1:** manchete + subtítulo + "Estudo publicado na …".
- **Slide 2:** "O que o estudo mostra", 3 ou 4 pontos curtos e a fonte original (autor, revista, ano).
- **Slide 3:** "Um jeito gostoso de repor as fibras do dia", os 4 sabores e o rodapé da CP.
- **Legenda:** gancho → o que o estudo mostrou → "E você, conhece um jeito fácil e gostoso de repor suas fibras?" → Pura Fibra (6 g de fibra, zero açúcar, zero caloria, OXXO) → revenda → hashtags.
- O texto não promete efeito do produto: mostra o estudo e apresenta a garrafa. Sem etiqueta de IA (é arte gráfica com fonte real).
- Gerar à mão: `python scripts/render_materia.py content/materias/<id>.json` → `out/materias/<id>/`.

## Reels também no Facebook (22/11/2026)
Cada Reel do Instagram pode sair também como **Reel na Página do Facebook** ligada à @beba.wellness, com a mesma legenda. Usa o mesmo `IG_TOKEN` (que já é o token da Página), sem chave nova.

- **Permissão:** o token precisa de `pages_manage_posts`, além das que já usa. Gere de novo o token da Página no Explorador da Graph API marcando também essa permissão (mesmo passo a passo da seção 2) e atualize o secret `IG_TOKEN`.
- **Ligar:** em Settings → Secrets and variables → Actions → aba **Variables**, crie `FB_REELS_ATIVO` com valor `sim`. Para desligar, troque para `nao`. Desligado, nada muda no Instagram.
- **Opcional:** `FB_PAGE_ID` (variável) com o ID da Página. Sem ele, o sistema descobre a Página pelo próprio token.
- Se o Facebook falhar, o Reel do Instagram já saiu e nada mais é afetado. O aviso no WhatsApp/Telegram mostra "Facebook: <link>" ou "Facebook: falhou".
- Script: `scripts/publish_fb_reel.py` (início → upload pelo link do GitHub Pages → publicação → espera ficar pronto).

## Artes de oferta do cupom (04/12/2026)
- Modelo do post de 13/11: arte com 50% OFF, preço, CUPOM: CPCOMERCIAL50 e a garrafa de um sabor; legenda abre com o cupom. Uma por sabor, em `content/ofertas.json` (textos da arte e da legenda ficam lá).
- Com `"ativo": true`, o disparo das 13h publica uma arte de oferta no lugar do Reel quando a última oferta saiu há mais de `intervalo_horas` (68 h, ou seja, a cada 3 dias). Os sabores se revezam.
- Prévia sem publicar: Actions → **Prévia das artes de oferta** → Run workflow; as imagens ficam no artefato da execução.
