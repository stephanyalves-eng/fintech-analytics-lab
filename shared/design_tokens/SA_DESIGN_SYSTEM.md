# SA Design System 2.0: regras para os visuais deste projeto

Status: **aplicado** aos 3 dashboards e ao one-pager do P2 em 2026-12-08, via `src/fintech_lab/shared/brand.py`.

Fonte: `SA Design System 2.0 · Portfolio.pdf` (30 páginas, 2026-11-14, **proposta aguardando revisão visual**). O PDF não é versionado aqui (22 MB); os valores estão transcritos em [`sa_tokens.json`](sa_tokens.json).

Vale para **todos os visuais**: dashboards Streamlit, gráficos Plotly, one-pagers HTML, screenshots, diagramas e materiais de publicação.

## Cor
- Canvas `Ivory 2 #FBF9F4`, superfície `Warm Ivory #F6F3E8`, texto `Graphite #2B2F2E`, texto secundário `Text Muted #4F615A`, ação/títulos `Deep Forest #06402B`.
- **Nunca texto** em Mineral Bronze (3,15:1), Muted Sage (2,27:1) ou Mist (2,12:1) sobre fundo claro. Texto de destaque usa `Bronze Text #8A4A1C`.
- Stone é só divisor decorativo; bordas de controles usam `Border Strong #6F857A`.
- Feedback: Success `#235F46`, Warning `#795300`, Error `#9B3434`, Info `#255A80`. Status sempre com ícone **e** rótulo, nunca só cor.
- Tema escuro: canvas Deep Forest, superfície Graphite, texto Ivory 2 (papéis em `sa_tokens.json`).

## Gráficos (mapeamento do projeto, derivado da paleta)
- Categorias, nesta ordem: Deep Forest, Blue `#376C8C`, Bronze Text, Plum `#705477`, Border Strong `#6F857A`; estendida: + Mineral Bronze, Graphite. Todas ≥ 3:1 sobre Ivory 2. Muted Sage (2,27:1) só em áreas/preenchimentos, nunca como única marca de uma série. Cor fixa por entidade, nunca por posição.
- Séries: realizado = Bronze Text; previsão = Deep Forest; plano/orçamento = Border Strong tracejado; comparação = Blue. Destaque pontual = Mineral Bronze. (Realizado em Graphite se confundia com a previsão em Deep Forest.)
- Grade em Stone, eixos em Border Strong. Rótulos diretos no primeiro, pico e último ponto quando couber.
- Como nos templates de dashboard do PDF: cada gráfico tem pergunta, granularidade e fonte/unidade no rodapé; avisar quando o eixo não começa em zero ("Axis starts at 80, not zero"); barras começam em zero; selo **DEMONSTRATION DATA / SYNTHETIC** visível.
- KPI indisponível mostra "Unavailable" + motivo ("Not zero"), nunca 0.

## Tipografia (Google Fonts, OFL)
- Títulos: Newsreader 400/500. Texto e UI: IBM Plex Sans 400/500/600. Números, código e eyebrows: IBM Plex Mono 400/500.
- Números com algarismos tabulares e unidade visível (ex.: `1,267 USD k`). Eyebrow: Mono 12 px, caixa alta, até 5 palavras.

## Layout e forma
- Espaçamento 4·8·12·16·24·32·48·64·96·128; cards 24 px (desktop) / 16 px (mobile).
- Grade 12/8/4 colunas (>1100 / 768–1100 / <768). Raio 4 px (controles), 8 px (painéis), pílula só em tags.
- Foco 2 px + 3 px de offset; alvo mínimo 44 × 44 px; animação 120–240 ms, removida com `prefers-reduced-motion`.

## Marca
- Logos só como SVG original (sem recolorir, cortar ou redesenhar). Dashboard: símbolo C2 Micro 24 px. Fundo escuro: arquivos mono-reversed.
- Arquivos em `shared/brand_assets/`, copiados sem edição do kit `brand-identity-kit-v1`: `SA-C2-editorial-mono-reversed.svg` (barra lateral escura) e `SA-C2-micro-light-64.png` (favicon). O nome entra como texto ao lado.
- Barra lateral dos dashboards: fundo Deep Forest, texto Ivory 2, texto secundário Dark Muted, foco Warm Ivory.
