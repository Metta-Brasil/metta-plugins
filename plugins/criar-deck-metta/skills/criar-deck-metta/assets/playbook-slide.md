---
title: "Playbook — Slide (apresentação institucional) Metta & Tiago"
aliases:
  - "playbook-slide"
  - "Como fazer slide Metta"
tags:
  - marca/metta
  - tema/design
  - tema/apresentacao
  - tipo/playbook
formato_consumo: instrucao
prioridade_carregamento: alta
versao: "1.0"
summary: "Playbook operacional pra produzir apresentação/deck Metta — slot blueprint, tokens canônicos pra slide 16:9, 5 padrões composicionais válidos, anti-padrões, pipeline e QA."
created: 2026-05-09
updated: 2026-05-09
---

# Playbook — Slide (apresentação institucional) Metta & Tiago

> **Por que esse doc existe:** apresentações institucionais Metta não têm skill dedicada. Ler antes de produzir qualquer deck, pra fugir de cliché corporate (slides empilhados de bullets, gráficos pizza, stock photos genéricos) e respeitar DNA editorial Metta.

## ⚡ TL;DR

- Deck institucional Metta tem **5 padrões composicionais válidos** (capa institucional · big number · pergunta retórica · prova nominal · manifesto)
- Tipografia **Display Large** carrega — não use fontes secundárias decorativas
- Foto editorial brasileira **decision-grade** — nunca stock cheery
- **Header bar** consistente em slides de conteúdo (logo · ano · tag-tema · linha divisória)

## §1. Slot Blueprint — estrutura de deck

```
[Capa] → [Agenda?] → [Section opener] → [Conteúdo (3-7)] → [Prova] → [Fechamento + CTA]
```

| Tipo | Função | Padrão composicional sugerido |
|---|---|---|
| **Capa** | Identidade + tese | Padrão 1 (capa institucional) |
| **Agenda** (opcional) | Mapa do que vem | Padrão 5 (manifesto/lista) |
| **Section opener** | Marcador de bloco | Padrão 1 ou 5 |
| **Conteúdo** | Tese + desenvolvimento | Padrão 3 (pergunta) ou 5 (manifesto) |
| **Prova** | Dado, case ou resultado | Padrão 2 (big number) ou 4 (prova nominal) |
| **Fechamento** | CTA + assinatura | Padrão 1 ou 2 |

### Regras editoriais não-negociáveis
- **1 ideia por slide** — slide sobrecarregado morre
- **Tipografia carrega** — texto é protagonista, foto/objeto é secundário
- **Prova é nominal** quando aplicável — só fontes do Banco de Provas e Cases (AMBI, Hiperzoo, CBA, Sicredi, PanVel, Korin, etc.)
- **Voz coerente** — Metta institucional analítica · Tiago pessoal conversacional
- **Português BR** — sem termos em inglês quando há equivalente direto

## §2. Tokens canônicos pra slide

### Tipografia (escala canônica DS)
| Role | Spec | Aplicação |
|---|---|---|
| **Display Large** | Expanded Semibold 650 · 132% · 56-99px · line 0.90 | Big number (R$8,2bi, +1.000) |
| **Title Large** | Expanded Heavy 870 · 132% · 64-80px · line 0.94 | Headline de capa, manifesto |
| **Headline Medium** | Expanded Semibold 650 · 132% · 40-44px · line 0.95 | Sub-headline + pergunta |
| **Body Large** | Regular Medium+ 590 · 100% · 24-32px · line 1.32 | Body explicativo |
| **Label Editorial** | Expanded Light 270 · 132% · 11px · ls 0.28em UPPER | Tag header bar |
| **CTA Button** | Expanded Bold 700 · 132% · 18-24px · UPPER | CTA pill preto |

**Família:** Zalando Sans Expanded (títulos/CTAs/labels) + Inter (body). NUNCA Arial/Helvetica/Roboto. Inter NUNCA em headline; Zalando NUNCA em body.

### Paleta canônica em slide
| Token | Uso |
|---|---|
| `charcoal` `#0C161B` | BG escuro · CTA pill · texto sobre claro |
| `night-100` `#FFFFFF` | BG claro · texto sobre dark |
| `night-95` `#EFF3F5` | BG canvas com leve textura |
| `yellow-50` `#FFBE18` | Símbolo Metta · sotaque editorial · destaque de palavra-chave |

### Spacing pra deck 16:9 (1920×1080)
- Padding canvas: 80-120px lateral · 60-80px vertical
- Header bar: y=40-80, full width, separador 1px (22% opacidade)
- Safe area conteúdo: 1760×920px centrais
- Big number bottom: 60-70% da altura (450-650px)
- CTA pill: padding 14×24px · radius 999px · text 18-22px UPPER

## §3. Padrões composicionais válidos (apenas estes 5 — não inventar)

1. **Capa institucional** — símbolo Metta watermark (12-20% opacidade) + lockup centralizado, BG charcoal. Abertura/transição/fechamento.
2. **Hero com big number** — header bar + texto centro-esquerda + CTA pill opcional + big number Display Large + foto pessoa BG full/right bleed. Prova de mercado/resultado.
3. **Pergunta retórica** — header bar + pergunta grande Expanded Heavy/Semibold + linha divisória amarela (3-6px×80-120px) + body. Abertura de tese/provocação.
4. **Prova nominal** — header bar + nome cliente Expanded Heavy + resultado (+X%/R$X/Nx) + body curto "como" + logo cliente mono. Validação social específica.
5. **Manifesto / lista** — header bar + setup 1 linha + 3-5 statements com em-dash "—", ritmo paralelo + assinatura. Valores/agenda/reframe.

## §4. Anti-padrões — o que NÃO fazer

**Composição:** slide com 4+ blocos · inventar layout fora dos 5 padrões · bullets genéricos (• tópico) · gráficos pizza/coluna Excel.
**Tipografia:** Inter/Arial/Helvetica em display · múltiplas famílias · texto centralizado em bloco longo · all-caps em body longo · headline com 1-2 palavras.
**Cor:** hex fora do DS · múltiplos acentos cromáticos (amarelo é UM accent) · BG vibrante saturado · glow/shadow/blur no logo.
**Imagem:** stock cheery · recortar sujeito humano · foto sem propósito · imagem stretchada.
**Editorial:** voz híbrida Metta+Tiago · cliché corporate · inventar números/cases · CTA early no meio · empresário tratado como problema (empresário é solução).

## §6. QA específico de slide — pré-entrega

**Estrutura:** canvas correto (16:9=1920×1080) · padrão composicional declarado · header bar consistente · 1 ideia por slide.
**Tipografia:** Zalando Sans Expanded (display) + Inter (body) · hierarquia clara · labels UPPER com tracking · sem mistura de famílias.
**Imagem:** sujeito íntegro · editorial brasileira · serve à tese · tratamento p/ integrar à paleta.
**Cor:** só tokens do DS · amarelo só como sotaque · logo SVG sem glow/shadow.
**Editorial:** voz coerente · cases de fontes canônicas · empresário como solução · português BR · CTA único no fechamento.

## §7. Exemplos canônicos por padrão

| Padrão | Exemplos no banco |
|---|---|
| 1 (capa institucional) | slide-capa-superar-as-metas |
| 2 (big number hero) | slide-r82bi-em-metas-batidas |
| 3 (pergunta retórica) | slide-quem-somos, slide-nossa-bandeira-e-clara |
| 4 (prova nominal) | slide-metta-e-especialista, slide-somos-lider |
| 5 (manifesto/lista) | slide-nossa-bandeira-e-clara |

## §9. Referências
- playbook-ad — irmão pra ad (estrutura paralela)
- manual-de-marca — princípios de aplicação visual
- Linha Editorial Mestre — pilares editoriais
- metta-tokens.css / metta-pptx-canonico.md — tokens visuais
