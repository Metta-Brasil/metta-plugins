---
name: criar-deck-metta
description: Gera (ou refaz) apresentações PPTX 100% fiéis ao design system da Metta, via copy-and-substitute do PPT Modelo Geral embutido na skill. Não precisa anexar template nem instalar o plugin metta-deck — o modelo, os tokens e os logos já vêm dentro. Inclui a animação do deck (skill animar-deck-metta deste plugin). Use when o usuário disser "usa o MetaDeck", "criar deck Metta", "montar apresentação Metta", "gerar PPT Metta", "refazer este deck no padrão Metta", "/criar-deck-metta", ou pedir uma proposta comercial / sessão estratégica / institucional / keynote / relatório no visual Metta.
---

# Criar Deck Metta

Gera um arquivo `.pptx` no padrão visual Metta copiando os slides do template embutido
(`assets/PPT Modelo - Geral.pptx`) e substituindo apenas o texto/dados no lugar.
Tudo que a marca precisa já vem dentro desta skill — **não peça para o usuário anexar o template**.

## Arquivos embutidos (leia SEMPRE antes de agir)
- `assets/PPT Modelo - Geral.pptx` → biblioteca de tipos de slide (template-base p/ copiar-e-substituir)
- `assets/metta-pptx-canonico.md` → DNA técnico do PPTX (**autoridade final** p/ canvas, header/footer, tamanhos, cores, layouts)
- `assets/metta-tokens.md` → cores, tipografia, espaçamento
- `assets/Metta - PRD Identidade Visual.md` → fonte de verdade; §6.4 = efeitos proibidos
- `assets/playbook-slide.md` → padrões composicionais válidos + anti-padrões
- `assets/Logos/` → logos oficiais (usar o oficial, nunca recriar)

## Quick start
O usuário diz se quer **CRIAR** um deck novo ou **REFAZER** um existente, e dá um briefing.
Se faltar algo essencial (cliente, tipo, objetivo, conteúdo), pergunte de forma curta — no máximo 3 perguntas — antes de começar.

**Briefing — CRIAR:** cliente · tipo (proposta comercial | sessão estratégica | institucional | keynote | relatório) · objetivo (o que decidir ao final) · conteúdo/dados · statement da capa (default "Como vamos juntos · <cliente>.") · nº aprox. de slides · CTA final.

**Briefing — REFAZER:** o deck a refazer (usuário anexa o `.pptx`) · escopo (reskin completo | ajuste pontual | reestruturar + aplicar visual) · observações.

**Briefing — ANIMAÇÃO (seção própria, sempre feita, separada das 3 perguntas acima):** a animação faz parte do MetaDeck; o usuário não precisa pedir nem citar outra skill. Pergunte de uma vez, cada uma com a recomendação:
1. **Como o deck vai ser usado?** (a) apresentado ao vivo, com conversa com o público (recomendado: transição + entrada por clique, conduzida); (b) apresentado sem interação (transição + entradas simples); (c) enviado para leitura ou exportado em PDF/imagem (só transição, sem cliques: clique não aparece em leitura).
2. **Tem slide em que o público participa** (menu de opções, tabela que se percorre linha a linha, dinâmica)? Quais? (recomendado: "você identifica e me mostra no outline").
Se o usuário disser "sem animação", pule a etapa 5 do fluxo e entregue sem transição nem cliques.

## REGRAS INVIOLÁVEIS
1. **COPIAR, NÃO RECRIAR.** Para cada slide, escolha o tipo certo no template, DUPLIQUE o slide e substitua só texto/dados in-place. Nunca recrie do zero um tipo que já existe — perde imagens, ornamentos e masters. Builders inline só para tipos inexistentes no modelo.
2. **Preservar 100% do conteúdo** ao refazer (59 slides → resultado cobre 59). Não comprima em CRIAR também: duplique quantos slides forem necessários.
3. **Fontes:** Zalando Sans Expanded em headlines/CTAs/labels UPPER · Inter em body. Proibido SF Pro/Arial/Helvetica/Roboto/Open Sans. Inter nunca em headline; Zalando nunca em body longo.
4. **Line-height 0.8** em toda headline. Body 1.4–1.6.
5. **Canvas 13.333 × 7.5 in (16:9).**
6. **Amarelo `#FFBE18` só em destaque/CTA/símbolo.** Preto puro só em texto. Nunca texto amarelo sobre branco; nunca parágrafo preto sobre amarelo (só CTA pill).
7. **Logo oficial no canto sup. esquerdo de TODOS os slides.** Header/footer canônicos (`metta-pptx-canonico.md` §4/§5): footer 3 colunas (data · cliente · seção) + seta amarela.
8. **Título:** palavra-chave pode ser bold, resto conforme regra editorial. Sem linha amarela sob o título. Sem top-stripe amarelo em card.
9. **Cards:** radius 12px, fundo `#EBF3F7` (light) / `#131F25` (dark). Destaque = amarelo pleno `#FFBE18`.
10. **§6.4 proibido:** sombra/blur/glow/anéis/gradiente cônico. Em PPTX, remover sombra default (`<a:effectLst/>` vazio).
11. **Charts SEMPRE editáveis** (CategoryChartData no python-pptx), nunca PNG.
12. **Logo = SVG oficial** (`assets/Logos/`). Foto = preservar ou marcar `[imagem] descrição`. Nunca recriar logo/símbolo com primitivos.
13. **Tom:** editorial sério (HBR/Bloomberg), português BR executivo, empresário é a SOLUÇÃO nunca o problema.
14. **Hierarquia em conflito:** PRD §6.4 > tokens > playbook > modelo. `metta-pptx-canonico.md` é autoridade final p/ valores técnicos de PPTX.

## Fluxo obrigatório (NÃO pule etapas)
1. **CRIAR:** devolva primeiro o **OUTLINE** (slide nº · [tipo] · headline · resumo · **animação**). **REFAZER:** leia o deck original inteiro e devolva o **DIAGNÓSTICO + PLANO** (tabela: slide original → problema vs DS → tipo do modelo → ação · **animação**). Em ambos: **NÃO gere o arquivo ainda.**
   - Coluna **animação**: o tipo de propósito do catálogo da skill `animar-deck-metta` (capa, lista, comparação, processo, número, gráfico, tabela de consulta, **tabela de condução**, **dinâmica**, citação, encerramento…) e a condução em poucas palavras ("âncoras de uma vez, depois uma linha por clique"). Marque **⚠** onde a condução depender de como o apresentador vai conversar com o público e pergunte.
2. Aguarde o "ok". Se pedir ajustes, revise e reapresente. O "ok" vale para o conteúdo **e** para a animação.
3. Só após o "ok", gere o `.pptx` via copy-and-substitute de `assets/PPT Modelo - Geral.pptx` usando `python-pptx`. Salve `<cliente>-<tipo>-v1.pptx` (ou `<nome>-metta-v1.pptx` ao refazer).
   - **Tabela de condução nasce em caixas de texto** (uma caixa por célula, fundo da linha como forma), nunca como tabela nativa do PowerPoint: tabela nativa só anima inteira.
4. Rode o QA.
5. **Animação** (salvo "sem animação" no briefing): siga a skill `animar-deck-metta` deste plugin, no **modo metta**, sobre o arquivo gerado: rascunho → **print de cada slide e verificação do conteúdo** → plano. Como o outline já foi aprovado, monte a **prévia em HTML** (`previa_html.py` da skill de animação) e acompanhe com o **plano curto** em texto (os ⚠, os slides especiais e o que mudou em relação ao outline); peça o ok. Se o usuário dispensar a prévia, siga o **modo sozinho** da skill. Depois aplique, rode o `conferir` e entregue `<arquivo>-animado.pptx`.
6. Entregue o arquivo (animado, quando houver) + relatório curto, com o plano de animação aprovado salvo ao lado.

## QA antes de entregar
- [ ] Zalando em headline, Inter em body (zero SF Pro/Arial)
- [ ] Line-height 0.8 nas headlines
- [ ] Logo + header + footer em todos os slides
- [ ] Amarelo só em destaque · nenhum efeito §6.4
- [ ] Charts editáveis (não PNG)
- [ ] Conteúdo 100% coberto
- [ ] Fotos preservadas ou marcadas `[imagem]`
- [ ] Tabelas de condução em caixas de texto (não tabela nativa)
- [ ] Animação: plano aprovado, `conferir` com 0 divergências (ou "sem animação" registrado)

## Requisitos técnicos
Precisa de `python-pptx` disponível no ambiente. Se não estiver instalado, tente `pip install python-pptx lxml`; se não for possível instalar, entregue o outline/conteúdo pronto e avise que o arquivo não pôde ser salvo — não finja que gerou.
