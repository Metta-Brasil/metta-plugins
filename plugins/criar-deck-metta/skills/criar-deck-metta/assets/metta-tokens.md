---
title: "Metta — Design Tokens"
aliases:
  - "Tokens"
  - "Design Tokens Metta"
tags:
  - marca/metta
  - status/normativo
  - tema/design
  - tipo/tokens
  - usado-por/skill-design-metta
formato_consumo: referencia-completa
prioridade_carregamento: 1
versao: 2.0
sucessor_de: _archive/refactor-2026-05-03-v2/metta-tokens-v1.md.bak
summary: "Design tokens Metta seguindo arquitetura 3-tier (ref/sys/comp) inspirada no Material Design 3 do Google. Source of truth de cores, tipografia, espaçamento, shape, elevation, motion. Distribuível pra outras áreas (cloud, propostas comerciais, apresentações). PRD e skills referenciam este arquivo."
created: 2026-04-28
updated: 2026-05-03
---

# Metta — Design Tokens v2.0

> **Status:** NORMATIVO. Fonte canônica de cores, tipografia, espaçamento, shape, elevation e motion. PRD, skills (`design-metta`) e código que aplicar a marca **leem** deste arquivo. Em conflito: este vence.
>
> **Arquitetura:** 3-tier (ref/sys/comp) seguindo Material Design 3 do Google. Cada tier tem responsabilidade clara, naming consistente, retrocompatibilidade preservada via aliases bridge.
>
> **CSS canônico:** `system-source/colors_and_type.css` é a tradução desta documentação em CSS importável.

---

## TL;DR (consulta rápida)

```css
/* COR */
background: var(--metta-sys-color-primary);          /* #FFBE18 */
color:      var(--metta-sys-color-on-primary);       /* #0C161B */
background: var(--metta-sys-color-surface);          /* tema-aware */
color:      var(--metta-sys-color-on-surface);

/* SHAPE */
border-radius: var(--metta-sys-shape-corner-md);     /* 12px */

/* SPACING */
padding: var(--metta-sys-spacing-5);                 /* 24px */

/* ELEVATION (suave) */
box-shadow: var(--metta-sys-elevation-2);

/* MOTION */
transition: all var(--metta-sys-motion-duration-medium) var(--metta-sys-motion-easing-standard);
```

---

## §1. Arquitetura — 3 tiers

```
TIER 3 — COMPONENT (--metta-comp-*)        tokens específicos por componente (CTA, card, label-pill)
                       ↑ aponta pra
TIER 2 — SYSTEM    (--metta-sys-*)         roles semânticos (primary, surface, typescale, shape, motion)
                       ↑ aponta pra
TIER 1 — REFERENCE (--metta-ref-*)         valores crus (paleta tonal, typeface, durations puras)
```

**Regra de ouro:**
- Código de produto (LP, ad, slide) → usa **comp** preferencialmente, **sys** se comp não existe
- Nunca importar **ref** direto em código de produto (exceto raríssimas exceções documentadas)
- Designer/dev: nova cor/tom → adiciona em **ref**, mapeia em **sys**, expõe em **comp**

---

## §2. TIER 1 — Reference Tokens

### 2.1 Paleta Yellow (primary brand) — escala tonal

| Token | HEX | Uso típico |
|---|---|---|
| `--metta-ref-palette-yellow-30` | `#B38400` | Darker — text on yellow surface |
| `--metta-ref-palette-yellow-40` | `#D9A100` | Inverse-primary em dark theme |
| `--metta-ref-palette-yellow-50` | `#FFBE18` | ★ default brand yellow |
| `--metta-ref-palette-yellow-55` | `#FFB618` | Solid variant — pressed state |
| `--metta-ref-palette-yellow-60` | `#FFC531` | Hover state |
| `--metta-ref-palette-yellow-70` | `#FFCE50` | Aux backgrounds |
| `--metta-ref-palette-yellow-80` | `#FFD66D` | Gradient mid |
| `--metta-ref-palette-yellow-90` | `#FFE3A6` | Gradient soft / on-primary-container dark |
| `--metta-ref-palette-yellow-95` | `#FFE4A1` | Soft fills — primary-container light |
| `--metta-ref-palette-yellow-99` | `#FFFAEC` | Whisper tint |

### 2.2 Paleta Night (neutral) — escala tonal

| Token | HEX | Uso típico |
|---|---|---|
| `--metta-ref-palette-night-5` | `#0A1013` | Deepest dark |
| `--metta-ref-palette-night-10` | `#0C161B` | ★ core dark — surface dark |
| `--metta-ref-palette-night-15` | `#131F25` | Surface container dark |
| `--metta-ref-palette-night-20` | `#1A2A35` | Elevated card dark |
| `--metta-ref-palette-night-25` | `#1E2D36` | Surface bright dark / container highest |
| `--metta-ref-palette-night-30` | `#2E3E47` | Slate panels |
| `--metta-ref-palette-night-40` | `#435965` | Bluegray default — on-surface-variant light |
| `--metta-ref-palette-night-50` | `#688594` | Bluegray light |
| `--metta-ref-palette-night-60` | `#75919F` | Bluegray soft |
| `--metta-ref-palette-night-70` | `#94B5C8` | On-dark muted |
| `--metta-ref-palette-night-80` | `#A8B3B9` | Dividers |
| `--metta-ref-palette-night-85` | `#B0CAD8` | Steel — on-surface-variant dark |
| `--metta-ref-palette-night-90` | `#C9DAE3` | Border de pills |
| `--metta-ref-palette-night-95` | `#EBF3F7` | Container high light / ice-blue |
| `--metta-ref-palette-night-97` | `#EFF3F5` | Container light / outline default |
| `--metta-ref-palette-night-99` | `#FAFCFD` | Container low light / ice |
| `--metta-ref-palette-night-100` | `#FFFFFF` | Surface light / on-primary |

### 2.5 Typeface

```css
--metta-ref-typeface-display:           'Zalando Sans Expanded'; /* display — títulos, H1, headlines, CTAs, labels UPPERCASE */
--metta-ref-typeface-body:              'Inter';                 /* body — parágrafos, subtítulos, captions */
/* SF Pro removida em 2026-05-27 (proprietária Apple, quebrava em Windows, não distribuível em PPTX). */
```

### 2.6 Type axes (raw)

```css
--metta-ref-axis-wdth-regular:  100;   /* font-stretch normal */
--metta-ref-axis-wdth-expanded: 132;   /* font-stretch expanded */
--metta-ref-axis-wght-light:    270;
--metta-ref-axis-wght-regular:  400;
--metta-ref-axis-wght-medium:   510;
--metta-ref-axis-wght-semibold: 650;
--metta-ref-axis-wght-bold:     700;
--metta-ref-axis-wght-heavy:    870;
```

---

## §3. TIER 2 — System Tokens (light theme default)

### 3.1 Color roles — Brand

| Token | Aponta pra | Uso |
|---|---|---|
| `--metta-sys-color-primary` | `yellow-50` (#FFBE18) | Primary brand, CTAs, accents |
| `--metta-sys-color-on-primary` | `night-10` | Texto sobre primary |
| `--metta-sys-color-primary-container` | `yellow-95` | Background sutil amarelo |

> **Não há roles `secondary` nem `tertiary`** — a Metta institucional opera com paleta dual (Yellow + Night).

### 3.2 Color roles — Surface (hierarquia)

| Token | Light | Dark | Uso |
|---|---|---|---|
| `--metta-sys-color-surface` | `night-100` | `night-10` | Background base da página |
| `--metta-sys-color-surface-container-low` | `night-99` | `night-10` | Cards padrão |
| `--metta-sys-color-surface-container` | `night-97` | `night-15` | Sections, tags |
| `--metta-sys-color-surface-container-high` | `night-95` | `night-20` | Cards elevated, hover states |
| `--metta-sys-color-on-surface` | `night-10` | `night-100` | Texto principal |
| `--metta-sys-color-on-surface-variant` | `night-40` | `night-85` | Texto secundário |

### 3.4 Typescale

| Role | Size | Weight | Stretch | LH | Case | Uso |
|---|---|---|---|---|---|---|
| `display-hero` | 100-142px | 870 (Heavy) | 132% | 0.88 | UPPER | Headline máximo impacto |
| `display-large` | 78-99px | 650 (Semibold) | 132% | 0.90 | sentence | Hero secundário, posters |
| `headline-large` | 44-51px | 870 | 132% | 0.82 | UPPER | Section openers |
| `headline-medium` | 40-44px | 650 | 132% | 0.95 | sentence | Subseções, callouts |
| `headline-small` | 28-32px | 590 | 100% | 1.05 | sentence | Sub-headlines, perguntas |
| `body-large` | 36-42px | 590 | 100% | 1.17 | sentence | Body em ad/story |
| `body-medium` | 30-35px | 590 | 100% | 1.20 | sentence | Pain points, listas |
| `label-large` | 26-28px | 540 | 132% | 1.0 | UPPER +10% ls | Tags, eyebrows large |

### 3.5 Shape

```css
--metta-sys-shape-corner-xs:    4px;     /* chips, badges */
--metta-sys-shape-corner-sm:    8px;     /* inputs, ícones */
--metta-sys-shape-corner-md:    12px;    /* cards padrão */
--metta-sys-shape-corner-lg:    20px;    /* cards grandes, modal */
--metta-sys-shape-corner-xl:    24px;    /* hero cards, breathing room */
--metta-sys-shape-corner-full:  999px;   /* CTAs pill, badges */
```

### 3.6 Spacing — 8pt grid

```css
--metta-sys-spacing-1:  4px;    --metta-sys-spacing-2:  8px;
--metta-sys-spacing-3:  12px;   --metta-sys-spacing-4:  16px;
--metta-sys-spacing-5:  24px;   --metta-sys-spacing-6:  32px;
--metta-sys-spacing-7:  48px;   --metta-sys-spacing-8:  64px;
```

---

## §7. REGRAS DURAS (PRD §6.4)

❌ **PROIBIDO em qualquer aplicação:**
- Glow no logo (box-shadow, inset shadow, filter drop-shadow com glow amarelo)
- Blur pesado em fotos (>20px)
- Sombras no logo · Outline/ghost no logo
- Recriar/redesenhar o logo em SVG/CSS — **sempre usar SVG oficial**
- Fonte que não seja Zalando Sans Expanded (display) ou Inter (body). SF Pro removida.
- Gradients cônicos ou radial amarromzado
- Bouncy/spring motion · Glow ambient atmosférico

---

> **Nota:** versão resumida pro kit de geração de PPT. Documento completo (motion patterns,
> aliases bridge, dark theme completo, changelog) vive no vault de design da Metta.
> Em conflito de valores entre este resumo e o `metta-pptx-canonico.md`, o canônico de PPTX vence.
