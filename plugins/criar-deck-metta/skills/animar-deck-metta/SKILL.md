---
name: animar-deck-metta
description: Use quando o Pedro pedir para animar um deck .pptx (da Metta ou de fora, de cliente ou de outra marca), ou para colocar transição e animação nos slides. O Claude lê cada slide (imagem e estrutura), interpreta o propósito dele, mostra o plano numa prévia em HTML, com os slides riscados na ordem em que cada quadro entra, para o usuário aprovar ou corrigir e só então aplica, com transição sóbria entre slides e entrada por clique na ordem da narrativa. Entra um .pptx e saem `<nome>-animado.pptx`, o plano aprovado (.json) e um relatório. Frases típicas, "anima esse deck", "coloca animação nos slides", "transição profissional no PPT", "faz os quadros entrarem um a um". Faz parte do plugin MetaDeck: o criar-deck-metta a chama sozinho na etapa final; também serve sozinha para animar um deck que já existe. NÃO use para criar o deck (criar-deck-metta), para vídeo (video-motion-sync) nem para PDF.
---

# Animar Deck (v2: interpretar, confirmar, aplicar)

A animação segue o **propósito** de cada slide, e não só a posição dos objetos. O Claude lê o slide, **mostra o que entendeu numa prévia em HTML** (os slides riscados, com os quadros numerados na ordem dos cliques) e o usuário confirma. O script só executa o que foi aprovado. O original nunca é alterado.

Por quê: a posição não diz a intenção. Quem montou o deck decidiu o que é destaque, o que é decoração e em que ordem a história se conta. A geometria acerta o molde Metta, mas erra deck de fora e erra a intenção até no molde (o slide de dinâmica é o exemplo clássico). Por isso a regra é **nunca aplicar sem o ok do usuário sobre o plano**, a não ser que ele dispense a prévia (ver "Modo sozinho").

## Decisões fechadas (não reabrir sem o Pedro pedir)

| Tema | Regra |
|---|---|
| Alvo | PowerPoint (desktop e Microsoft 365). Google Slides e Keynote entendem só parte; avisar. |
| Leitura | Imagem de cada slide **mais** a estrutura (objetos, ids, textos, parágrafos). Sem imagem, a leitura fica cega para destaque e hierarquia: só vale como último recurso, com aviso. |
| Modo | **metta** (deck do molde Metta/Metadeck): a geometria faz o rascunho do que é fixo e o Claude revisa. **externo** (qualquer outro): a leitura é do Claude do começo ao fim; o script só aponta placeholders de título/rodapé e fundos. |
| Transição | Uma só no deck. **Morph** 700 ms no modo metta (os fixos recebem nomes `!!` para ficarem parados). **Fade** 700 ms no modo externo, porque sem nomes casados o Morph faz saltos estranhos. Aparece no plano para o usuário trocar. |
| Entrada | Por clique. Fade + subida curta, 400 ms, desaceleração, **sem mola nem overshoot** (manual Metta). 150 ms entre grupos do mesmo clique. Vale como padrão também em deck de fora. |
| Ordem | Segue a **narrativa**, não a leitura esquerda→direita. Problema antes da solução, número antes da explicação, destaque por último. Quando a ordem fugir da leitura natural, o plano diz o motivo em uma linha. |
| Cliques | Padrão: até 4 por slide. Exceções: slide de **dinâmica**, **tabela de condução** e pedido do usuário. |
| Verificação do conteúdo | **Obrigatória e antes de qualquer plano.** O Claude olha o print de cada slide e descreve para si como o conteúdo vai ser **conduzido** na apresentação: é para ler de uma vez, para revelar aos poucos ou para conversar item a item com o público? Tabela é o caso mais comum: decidir se é de consulta ou de condução. Na dúvida, pergunta ao usuário que acionou a skill; nunca escolhe em silêncio. |
| Lista numa caixa só | Tipo **lista**: pode entrar por parágrafo (`id:pK`). Mais de 4 itens: agrupar para caber em 4 cliques. Nunca por palavra ou letra. |
| Nunca anima | Logo, título, subtítulo, cabeçalho, rodapé, linha-base, fundo e ornamento. |
| Capa, abertura de seção e encerramento | Só a transição. |
| Animação que já existe | Modo metta: substitui. Modo externo: o plano lista os slides que já têm animação do autor e pergunta: substituir, manter ou decidir slide a slide. |
| Fora da v2 | Animação de saída, por palavra/letra, som, ênfase, caminho de movimento, vídeo de prévia. |

## Catálogo de propósitos (tipo → receita)

O Claude classifica cada slide num destes tipos. A receita é o ponto de partida, e o propósito específico do slide manda.

| Tipo | Como reconhecer | Receita |
|---|---|---|
| **capa** | Primeiro slide, nome do evento/cliente, data | Só transição. |
| **abertura** | Separador de seção, frase curta, número de capítulo | Só transição. |
| **lista** | Pontos paralelos (3 dicas, 4 pilares) | Um clique por item, na ordem do texto. |
| **comparação** | Lado a lado: antes × depois, nós × eles, meta × realizado | Lado A, depois lado B. Se houver conclusão, ela entra por último. |
| **processo** | Etapas em sequência, setas, linha do tempo, funil | Uma etapa por clique, na ordem do fluxo (agrupar se passar de 4). |
| **número** | Um número grande é a mensagem | O número primeiro; a explicação no clique seguinte. |
| **gráfico** | Gráfico nativo ou feito de formas | O gráfico entra inteiro; o comentário/insight entra depois. |
| **tabela de consulta** | Grade de dados para ler, sem conversa linha a linha (resultados, apêndice, régua de referência) | A tabela entra inteira, num clique. O destaque, se houver, entra depois. |
| **tabela de condução** | Tabela que o apresentador percorre com o público: a 1ª coluna é o rótulo/âncora (característica, produto, etapa) e as demais são o que se conversa sobre ele (o que o cliente ganha, complemento, pergunta) | Clique 1: o cabeçalho e a **coluna-âncora inteira**. Depois, **um clique por linha**: as demais colunas daquela linha entram juntas, em sequência da esquerda para a direita (150 ms). O fundo/listra da linha vai com a coluna-âncora. Pode passar de 4 cliques (é interação com o público, como a dinâmica). Ex.: Característica → O que o cliente ganha; Âncora → Complementos + O que ganha + A pergunta que abre. |
| **dinâmica** | Menu de opções que o apresentador percorre com o público (menu → detalhe) | (1) a lista de opções de uma vez; (2) um clique por opção, mostrando o que há nela; (3) o destaque (dourado) por último; (4) a legenda vem junto com o último clique. Pode passar de 4 cliques. |
| **citação** | Frase de efeito, depoimento | Tudo junto, ou a frase e depois o autor. |
| **encerramento** | Obrigado, próximos passos de fechamento, contato | Só transição. |
| **imagem** | Foto ou print é o conteúdo, com pouco texto | Normalmente só transição. Se houver legenda que comenta a imagem, ela entra depois. |
| **outro** | Não se encaixa | O Claude descreve o propósito e propõe a ordem; sempre com ⚠. |

## Fluxo

Os scripts ficam em `scripts/` ao lado deste arquivo. Use `python -X utf8` no Windows e `python3` no Linux/VPS. Dependências: `pip install python-pptx lxml pillow`; para as imagens, `pywin32` (Windows com PowerPoint) ou LibreOffice com `pymupdf` (Linux). Grave tudo numa pasta de trabalho temporária, **nunca dentro da pasta do deck**, exceto as entregas finais.

1. **Confirme o deck de entrada.** Se o usuário não disse, pergunte (uma pergunta curta).
2. **Leia a estrutura.**
   `python animar_deck.py rascunho "<deck>.pptx" -o <trabalho>` gera `rascunho.md` (para ler) e `rascunho.json`. O modo (`metta`/`externo`) é escolhido sozinho pelo nome e tamanho do arquivo; force com `--modo` se estiver errado. Cada objeto aparece com `id`, tipo, posição, fonte, texto e parágrafos (`p0`, `p1`…), e o rascunho traz a sugestão de cliques pela geometria.
3. **Exporte as imagens.**
   `python exportar_slides.py "<deck>.pptx" <trabalho>/img --largura 1100` (PowerPoint; no Linux cai no LibreOffice e avisa que o render pode diferir). Em deck grande, monte folhas de contato (6 a 9 slides por imagem) para ler mais rápido e abra o slide individual quando a folha não bastar.
4. **Verifique o conteúdo pelo print e interprete cada slide.** Primeiro olhe a imagem e responda: o que o apresentador faz com este slide diante do público (lê, revela, conversa item a item)? Tem tabela? De consulta ou de condução? Tem menu de opções (dinâmica)? Só depois abra o rascunho para achar os ids. Para cada slide decida: o propósito em uma frase, o tipo do catálogo, o que fica parado e os cliques (que objetos, por id, em que ordem e por quê). Marque com **⚠** quando tiver dúvida real: ambiguidade de propósito, objeto que pode ser decoração ou conteúdo, ordem que depende de como o apresentador conduz, ou imagem que não bate com a estrutura.
5. **Monte a prévia em HTML e pare.** Grave o plano proposto em `<trabalho>/plano.json` (formato abaixo; use o campo `duvida` nos slides com ⚠) e rode `python previa_html.py <trabalho>/rascunho.json <trabalho>/plano.json <trabalho>/img <trabalho>/previa.html --titulo "<nome do deck>"`. A prévia mostra cada slide como imagem, com os quadros riscados e numerados na ordem em que entram, o que fica parado tracejado, o propósito e a ordem dos cliques ao lado, e um filtro "só os slides com ⚠". Entregue o `previa.html` ao usuário, com o plano curto em texto (formato abaixo) dizendo o que ele precisa olhar primeiro. **Pare.** Não gere o .pptx antes do ok.
6. **Corrija até o ok.** O usuário abre a prévia e responde "ok" ou corrige pelo número do slide ("7 não é assim, é tudo de uma vez"; "12: é dinâmica"). Ajuste o plano, gere a prévia de novo e diga só o que mudou.
7. **Grave o plano aprovado** em `<deck>-plano-animacao.json`, ao lado do deck (formato abaixo). Se o deck mudar pouco depois, reaproveite o plano em vez de reinterpretar tudo; confira os ids no rascunho novo.
8. **Aplique.** `python animar_deck.py aplicar "<deck>.pptx" "<deck>-plano-animacao.json"` grava `<deck>-animado.pptx` e `<deck>-animado-relatorio.md`. Leia os avisos (id inexistente, objeto animado duas vezes, mais de 4 cliques) e resolva antes de entregar.
9. **Confira (Windows).** `python animar_deck.py conferir "<deck>-animado.pptx" "<deck>-plano-animacao.json"` abre no PowerPoint e compara os cliques de cada slide com o plano.
10. **Entregue** o arquivo e diga como testar: modo Apresentação (F5), avançando com a seta; os efeitos aparecem em Animações > Painel de Animação. A prévia aprovada fica ao lado do deck como registro do que foi combinado.

## Formato do plano curto (texto que acompanha a prévia)

Em linguagem humana, **sem id de objeto**. Os slides com ⚠ vêm primeiro. Slides repetidos são agrupados numa linha.

```
Deck: <nome> — <N> slides — modo <metta|externo> — transição <Morph|Fade>
[se houver] Já têm animação do autor: slides 12, 40, 41. Substituo, mantenho ou decido slide a slide?

⚠ Preciso da sua confirmação
- Slide 7 — <tipo> — <propósito em uma frase>
  Parado: <o quê>. Clique 1: <…>. Clique 2: <…>.
  Dúvida: <a dúvida específica, com a minha aposta>

Demais slides
- Slide 1 — capa — só transição
- Slides 3 a 6 — lista — um clique por item; parado: título e rodapé
- Slide 8 — comparação — <propósito>. Clique 1: o antes (3 problemas). Clique 2: o depois. Clique 3: a conclusão em dourado (por último, porque é a mensagem).
```

Dentro do criar-deck-metta (o deck acabou de ser criado e o propósito de cada slide já é conhecido), mostre o **plano curto**: só os ⚠, os slides especiais (dinâmica, mais de 4 cliques, ordem fora da leitura) e uma linha "demais slides: receita padrão do tipo". Peça o ok do mesmo jeito.

## Modo sozinho (sem a prévia)

O padrão é mostrar a prévia e esperar o ok. Se o usuário dispensar ("não precisa me trazer", "faz direto", "faz sozinho"), a skill faz tudo sem parar:

1. Os passos 2 a 4 continuam iguais: a verificação do conteúdo pela imagem é obrigatória mesmo sem prévia.
2. Em cada dúvida (⚠), o Claude escolhe a própria aposta. Nunca pergunta.
3. Grava o plano com `"autonomo": true` e a lista das apostas em `"apostas"` (slide e o que decidiu).
4. Aplica e confere (passos 8 e 9).
5. Na entrega, o relatório abre com **"Decisões que tomei sozinho"**, slide a slide, para o usuário corrigir depois, e o aviso: feito sem o seu ok; **custa mais tokens** e **não garante 100% de similaridade** com o que você queria, porque só você confirma a intenção.

Limites no modo sozinho: animação que o autor já colocou em deck de fora **fica como está** (não substitui); tabela nativa de condução entra **inteira** e o relatório avisa; transição é a padrão do modo.

## Formato do plano aprovado (`<deck>-plano-animacao.json`)

```json
{
  "modo": "metta",
  "transicao": "morph",
  "manter_animacao": [],
  "slides": {
    "4": {"tipo": "comparacao", "proposito": "meta x realizado de novembro",
          "cliques": [
            {"entra": [["12", "13"]], "nota": "a meta"},
            {"entra": [["15"], ["16"]], "nota": "o realizado, loja a loja"},
            {"entra": [["20"]], "nota": "a conclusao em dourado"}]},
    "9": {"tipo": "lista", "proposito": "3 atitudes do gerente",
          "cliques": [{"entra": [["7:p0"]]}, {"entra": [["7:p1"]]}, {"entra": [["7:p2"]]}]}
  }
}
```

- `cliques` é a lista de cliques. `entra` é a lista de **grupos**: os grupos entram um após o outro (150 ms), e os alvos dentro de um grupo entram juntos.
- Alvo: `"id"` (objeto inteiro), `"id:pK"` (parágrafo K) ou `"id:pK-M"` (parágrafos K a M). Ids e parágrafos vêm do `rascunho.md`.
- Slide ausente do plano, ou com `"cliques": []`, fica só com a transição.
- `duvida` (opcional, por slide): o texto do ⚠ que aparece na prévia. `autonomo` e `apostas` (opcionais, no topo): só no modo sozinho.
- `manter_animacao`: slides em que a animação original do autor fica intacta (só no modo externo, quando o usuário escolher).
- **Tudo o que não está num clique fica parado.** Não é preciso listar os fixos.
- Objeto agrupado no PowerPoint (`grupo`) anima como uma peça só. Se precisar separar, avise o usuário: é preciso desagrupar no PowerPoint.

## Armadilhas conhecidas

- **Fundo que parece conteúdo:** foto ou forma grande atrás do texto. Se animar, o slide pisca. Na dúvida, fica parado.
- **Texto e forma sobrepostos** (card = retângulo + texto): entram juntos no mesmo grupo, senão o texto aparece flutuando antes do card.
- **Legenda/nota de rodapé** do conteúdo: entra junto com o último clique, nunca sozinha.
- **Slide de dinâmica:** o erro é mostrar tudo de uma vez, o que impede o apresentador de conduzir a conversa.
- **Tabela de condução entrando inteira:** mesmo erro. Se a tabela tem rótulo de um lado e "o que se fala sobre ele" do outro, é condução: âncora primeiro, depois linha a linha.
- **Tabela nativa do PowerPoint** (tipo `tabela` no rascunho): o PowerPoint só anima a tabela inteira, nunca célula por célula. Se ela for de condução, avise o usuário e ofereça: (a) entrar inteira, ou (b) refazer a tabela com caixas de texto para revelar linha a linha. No criar-deck-metta, tabela de condução já deve nascer em caixas.
- **Deck vertical ou fora do 16:9:** as faixas do molde Metta não valem; a leitura é pela imagem.
- **Slide oculto:** recebe a transição, mas a animação interna só se o usuário pedir.

## Hermes/Starrk (Linux)

O caminho testado é o Windows com PowerPoint. No Linux, o `exportar_slides.py` tenta o LibreOffice. Se não houver, a leitura segue só pela estrutura, e o plano avisa no topo: "leitura feita sem imagem: confira com mais atenção". O passo `conferir` não existe no Linux.
