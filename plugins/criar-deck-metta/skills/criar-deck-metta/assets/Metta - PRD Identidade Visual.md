---
title: "Metta — PRD Identidade Visual (resumo pro kit de PPT)"
aliases:
  - PRD Identidade Visual
  - Fonte de Verdade Metta
tags:
  - marca/metta
  - status/normativo
  - tema/design
formato_consumo: referencia
versao: "resumo-kit-1.0"
summary: "Versão resumida do PRD de Identidade Visual da Metta, focada no que governa geração de PPT: essência de marca, hierarquia de decisão, §6.4 efeitos proibidos, tipografia e cor. Documento completo vive no vault de design da Metta."
---

# Metta — PRD Identidade Visual (resumo pro kit de PPT)

> **Status:** NORMATIVO. Em qualquer conflito de regra visual, **este documento vence** (§6.4 acima de tokens, playbook e modelo).
>
> ⚠️ **Nota:** esta é a versão resumida embarcada no kit de geração de PPT. O PRD completo (com §0 hierarquia, manifesto, aplicação por mídia) vive no vault de design da Metta. Para o que governa um deck, o conteúdo abaixo é suficiente.

## §1. Essência da marca

**Metta** = ecossistema de inteligência comercial pra empresários (R$ 50M-300M de faturamento). Não é consultoria de vendas genérica, não é treinamento motivacional. É **ciência comportamental + dados concretos + execução mão-na-massa + garantia de resultado**.

**Tom institucional:**
- Racional primeiro, humano depois
- Decision-grade — fala com o dono da empresa, não com o gerente
- Provas concretas (R$ 8,2bi em metas batidas, +1.000 empresas)
- Editorial sério, tipo HBR / Bloomberg Businessweek
- Português brasileiro executivo (sem inglês quando há equivalente — "stretch goal" → "meta audaciosa")
- **Empresário é a SOLUÇÃO, nunca o problema** — quem decide, instala e executa a virada. Nunca acusar ("você é o gargalo").

## §2. Hierarquia de decisão (em conflito, quem vence)

```
PRD §6.4 (efeitos proibidos)  >  metta-tokens  >  playbook-slide  >  PPT Modelo Geral  >  improviso
```

## §3. Cor

| Papel | Token | Hex |
|---|---|---|
| Brand primary | yellow-50 | `#FFBE18` |
| Surface dark | night-10 | `#0C161B` |
| Surface light | night-100 | `#FFFFFF` |
| Container light | night-95 | `#EBF3F7` |
| Text muted (light) | night-40 | `#435965` |
| Text muted (dark) | night-85 | `#B0CAD8` |

**Regras de cor:**
- **Amarelo só em destaque/CTA/símbolo** — nunca como fundo de área grande nem decoração distribuída. Um accent, não paleta.
- **Preto puro `#000000`** só em texto/dark surface (contraste máximo, raro).
- Slide dark → texto branco/muted + accent amarelo. Slide light → texto preto/muted + accent amarelo.
- NUNCA texto amarelo sobre branco. NUNCA texto preto sobre amarelo em parágrafo (só em CTA pill).

## §4. Tipografia

- **Display / títulos / headlines / CTAs / labels UPPERCASE** → **Zalando Sans Expanded**
- **Body / subtítulos / parágrafos / captions** → **Inter**
- Inter NUNCA em headline. Zalando NUNCA em body longo.
- **SF Pro removida** (proprietária Apple, quebra em Windows, não distribuível em PPTX). Arial/Helvetica/Roboto/Open Sans proibidas.
- Headline em Google Slides / PPTX exportado: **line-height 0.8**.

## §6.4 — EFEITOS PROIBIDOS (regra dura — vence tudo)

❌ Proibido em qualquer aplicação Metta:
- Glow no logo (box-shadow, inset, filter drop-shadow com glow amarelo)
- Sombra / outline / ghost no logo
- Recriar/redesenhar o logo em SVG/CSS manual — **sempre usar o SVG oficial**
- Blur pesado em fotos (>20px)
- Fonte fora de Zalando Sans Expanded (display) / Inter (body)
- Gradients cônicos ou radial amarromzado (só lineares)
- Bouncy / spring / overshoot motion
- Glow ambient atmosférico (Metta é editorial, não atmosférico)
- **Em PPTX especificamente:** sombra default em card/chart/shape (remover via `<a:effectLst/>` vazio) · anéis concêntricos · top-stripe amarelo em card · linha amarela accent sob o título · charts como imagem (sempre editáveis)

## §7. Imagem

- Foto editorial brasileira **decision-grade** — nunca stock cheery (high-five, handshake, sorriso exagerado)
- **Nunca recortar o sujeito humano principal** — sempre íntegro
- Toda imagem reforça a tese do slide (não é decoração)
- Símbolo/medalha/troféu/ícone fotográfico = SVG oficial ou placeholder `[imagem] descrição` — nunca recriar com primitivos

## Conexões
- metta-tokens.md — tokens completos
- metta-pptx-canonico.md — DNA técnico do PPTX (autoridade final pra deck)
- playbook-slide.md — padrões composicionais
