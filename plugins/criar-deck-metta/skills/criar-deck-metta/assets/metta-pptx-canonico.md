---
title: "Metta — PPTX Canônico (DNA do PPT Modelo Geral)"
aliases:
  - PPTX Canônico
  - DNA do Modelo Geral
tags:
  - design/pptx
  - design/tokens
  - usado-por/skill/criar-slide-metta
  - prioridade/alta
formato_consumo: doc_estrutural
prioridade_carregamento: alta_demanda
versao: 1.0
summary: "Especificação técnica DEFINITIVA do PPTX Metta extraída por análise shape-a-shape do PPT Modelo Geral.pptx (25 slides referência). Fonte da verdade pra builders.py e criar-slide-metta skill."
created: 2026-05-25
updated: 2026-05-25
---

## TL;DR

Esta é a especificação **canônica** do PPTX Metta. Extraída direto do `PPT Modelo - Geral.pptx` por análise shape-a-shape. Toda decisão de layout, tipografia, cor, posição NESTE documento é AUTORIDADE FINAL sobre qualquer assumption anterior.

Se um valor canônico aqui difere de outro doc (incl. `metta-tokens.md`, `criar-slide-metta` SKILL, `prompt-pptx-metta-master.md`), **este vence**.

## Quando consultar

- ANTES de tocar qualquer builder em `builders.py`
- Validar fidelidade de output da skill `/criar-slide-metta`
- Treinar humanos/agentes em padrão Metta PPTX
- Briefar designer pra apresentação Metta no Figma/Canva

## §1. Canvas

| Atributo | Valor |
|---|---|
| Width | 13.333 in |
| Height | 7.500 in |
| Aspect | 16:9 widescreen |

## §2. Paleta canônica

### Backgrounds
| Token | Hex | Uso |
|---|---|---|
| **`bg-dark`** | `#0C161B` | BG slides escuros (capa dark, section divider, slides de prova/método) |
| **`bg-light`** | `#FFFFFF` | BG slides claros padrão |
| **`bg-light-cool`** | `#F2F7FC` | BG capa light (off-white frio · variação da capa) |

### Containers (cards/blocos)
| Token | Hex | Uso |
|---|---|---|
| **`container-dark`** | `#131F25` | Container/card sobre `bg-dark` (ex: cards da equação) |
| **`container-light`** | `#EBF3F7` | Container/card sobre `bg-light` (ex: logos no wall, KPI rows, cards equipe) |

### Texto sobre dark
| Token | Hex | Uso |
|---|---|---|
| **`text-on-dark-bold`** | `#F2F7FC` | Headline/title em slide dark (off-white frio) — preferido sobre `#FFFFFF` puro |
| **`text-on-dark-pure-white`** | `#FFFFFF` | Pure white — usado SÓ em casos específicos (ex: unidade de big number, section divider) |
| **`text-on-dark-muted`** | `#B0CAD8` | Body/subtítulos/eyebrow/footer em slide dark |

### Texto sobre light
| Token | Hex | Uso |
|---|---|---|
| **`text-on-light-bold`** | `#0C161B` | Headline/title em slide light |
| **`text-on-light-muted`** | `#435965` | Body/subtítulos/eyebrow/footer em slide light |
| **`text-on-light-soft`** | `#111E25` | Variante leve do bold (subline capa light) |

### Yellow
| Token | Hex | Uso |
|---|---|---|
| **`yellow-pure`** | `#FFBE18` | Brand primary · big numbers, ícones, accent line, card destaque pleno, arrow no light |
| **`yellow-soft`** | `#FFE4A1` | Primary container · uso RARO (manter como token mas usar só pra ANTES/DEPOIS) |

### Cor de texto em card yellow
Sobre `yellow-pure` (#FFBE18) o texto SEMPRE é `bg-dark` (#0C161B) — preto sobre amarelo.

## §3. Tipografia

### Família única (sem fallbacks)
| Role | Font family | Uso |
|---|---|---|
| **Heads** | `Zalando Sans Expanded` | Titles, big numbers, eyebrows, labels UPPER, CTA, números, siglas |
| **Body** | `Inter` | Body, parágrafos, subtítulos, captions, labels descritivas |

### Sizes canônicos (pt)

| Role | Size | Bold? | Cor |
|---|---|---|---|
| Capa display | 55 | bold (alternando regular pra ênfase editorial) | text-on-bg |
| Section divider title | 72 | bold | `#FFFFFF` puro (em dark) |
| Quem somos title (slide dedicado coluna estreita) | 70 | bold + regular alternados | `#FFFFFF` |
| Title content (slide padrão) | **30** | bold | text-on-light-bold ou text-on-dark-bold |
| Subtitle / subhead Inter | 12 | regular | text-on-*-muted |
| Big number (valor) | 165.6 | bold | yellow-pure |
| Big number (unidade) | 174.9 | **regular** (não bold!) | `#FFFFFF` ou text-on-bg-bold |
| Card label (KPI sigla) | 14 | bold | text-on-light-bold |
| Card body Inter | 11-12 | regular | text-on-*-muted |
| Logo wall label | 14 | bold | `#435965` (NUNCA yellow) |
| Header eyebrow | **9** | bold | `#435965` (light) / `#B0CAD8` (dark) |
| Footer date/cliente/section (MAIN) | 8 | regular | `#435965` (light) / `#B0CAD8` (dark) |
| Footer arrow ↗ | 10 | bold | `#FFBE18` (light) / `#F2F7FC` (dark) — varia por theme |

### Truque editorial (split bold/regular em titles)

**Regra DEFAULT (titles de slide content):** title TODO bold. Primeira letra pode ficar em run separado mas weight = bold idêntico.

**Regra EDITORIAL (titles especiais — quem somos, divider editorial, equação):** alterna bold em PALAVRAS-CHAVE e regular em CONECTIVOS.

Exemplos confirmados do modelo geral:
- Slide 4 (quem somos): `**Quem** somos` → "Quem" bold + " somos" regular
- Slide 6 (section divider editorial sobre foto): `**Somos** especialistas **em resultados.**` → 3 runs (bold + regular + bold)
- Slide 13 (equação): `A equação da **meta batida**` → "A equação da" regular + " meta batida" bold

**Implementação:** parametrizar como string markdown-like onde `**word**` = bold e o resto = regular. Quando o input não tem nenhum `**`, default = tudo bold.

## §4. Header canônico (3 variações)

### MAIN (slides padrão de conteúdo)
```
[LOGO 1.067×0.32]     EYEBROW 9pt bold anchor=MIDDLE      CLIENTE 9pt bold align=RIGHT
x=0.4 y=0.317         x=2.0 y=0.32 w=7.0 h=0.25            x=8.0 y=0.32 w=4.9 h=0.25
──────────────────────────── divider line ────────────────────────────
                                                              y=0.72 x=0.4 w=12.5
```

### COMPACT (capa, splits)
```
[LOGO 0.903×0.25 — mini]    DATE 6pt bold anchor=TOP
x=0.556 y=0.389              x=11.944 y=0.444 w=0.584 h=0.111
```
(sem eyebrow/cliente full · sem divider · header levíssimo)

### MICRO (slides com foto editorial bleed)
Sem header tradicional. Apenas eyebrow micro:
```
EYEBROW 8pt bold
x=0.556 y=0.389 w=1.646 h=0.132
```

## §5. Footer canônico (3 variações)

### MAIN
```
──────────────────────────── divider line ─────────────────
                                                       y=7.0 x=0.4 w=12.5
DATE 8pt regular   CLIENTE 8pt regular   SECTION 8pt regular   ↗ 10pt bold
x=0.4 align=LEFT   x=5.5 align=CENTER    x=10.0 align=RIGHT     x=12.6 align=RIGHT
y=7.15 w=3.0 h=0.3 y=7.15 w=3.0 h=0.3    y=7.15 w=2.5 h=0.3     y=7.15 w=0.3 h=0.3
```

### MICRO (slide com foto editorial bleed full)
```
DATE 6pt bold     CLIENTE 6pt bold     SECTION 6pt bold     → 10pt bold (não ↗!)
y=7.069 h=0.111   y=7.069 h=0.111      y=7.069 h=0.111      y=7.007 h=0.188
```

## §6. Layouts canônicos por tipo de slide

### 6.1 Capa dark (slide 1)
- BG: `bg-dark` (#0C161B)
- Picture ornamental: x=2.828 y=-2.134 w=10.661 h=10.429 (bleed superior direito)
- Logo mini: x=0.556 y=0.389
- HEADLINE big: x=0.54 y=2.616 w=6.784 h=2.502 (bloco lado ESQUERDO; PICTURE ocupa direita) — Size 55pt bold cor `#F2F7FC`
- Subline: x=0.67 y=4.464 Inter 10pt regular cor `#B0CAD8`
- Footer COMPACT (h=0.135)

### 6.3 Section divider (slides 3, 10, 15, 19)
- 2 variações: **yellow full bleed** (BG `#FFBE18`, title `#0C161B`) ou **dark + clean** (BG `bg-dark`, title `#FFFFFF`)
- Title centralizado: x=0.4 y=3.169 w=12.5 h=1.151 align=CENTER size **72pt** bold

### 6.5 Prova social big number (slide 5)
- BG: `bg-dark` · Picture foto bleed direita
- BIG NUMBER (valor): Zalando Expanded **165.6pt** bold cor yellow
- BIG NUMBER (unidade): size **174.9pt regular** cor `#FFFFFF`

### 6.7 Logo wall (slide 7)
- BG: `bg-light` · Grid 4×2 logos · Card bg #EBF3F7 · Label Zalando 14pt bold cor `#435965`

### 6.8 Indicadores / KPIs (slide 11)
- BG: `bg-light` · Rows bg #EBF3F7 · Icon "+" yellow · Sigla 14pt bold `#0C161B` · Nome 12pt Inter `#435965`

### 6.9 Equação (slide 13)
- BG: `bg-dark` · 4 cards (3 vars bg `#131F25` + 1 resultado bg `#FFBE18` pleno) · **SEM top stripe yellow** · Operadores `× × =` 36pt bold `#B0CAD8`

### 6.14 Charts editáveis (slides 20-23)
- Bar grouped, Donut, Area, Waterfall — todos editáveis (CategoryChartData), nunca PNG

## §7. Anti-padrões CONFIRMADOS (NÃO usar)

1. ❌ **Anéis concêntricos** (PRD §6.4) — não há em nenhum slide
2. ❌ **Top stripe yellow em card** — cards do modelo NÃO têm stripe
3. ❌ **Linha yellow accent 2.5pt sob title** — não há em nenhum slide
4. ❌ **Eyebrow header em cor yellow** — eyebrows são `#435965`/`#B0CAD8`, nunca yellow
5. ❌ **Yellow soft (#FFE4A1) como card highlight** — highlight é YELLOW PLENO #FFBE18
6. ❌ **Title height 0.7in** — títulos de 30pt cabem em 0.404 (h=0.5 max)
7. ❌ **Big number 190pt + body grudado** — 165pt + unidade separada 175pt regular
8. ❌ **SF Pro** — não aparece em lugar nenhum do modelo (só Zalando + Inter)

## Conexões

- reference-skill-criar-slide-metta
- metta-tokens
- prompt-pptx-metta-master
