<p align="center"><img src="assets/demo.gif" alt="ARA 1906 demo" width="720"></p>

<p align="center"><img src="assets/logo.svg" alt="ARA 1906 logo" width="120"></p>

# ARA 1906 — Diário de Fermentação

**Proporção de sal, janela de temperatura, alerta de pH e notas de degustação para cada pote — offline.**

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

![CI](https://github.com/allyxzs/ara1906/actions/workflows/ci.yml/badge.svg)

## O que faz

O ARA 1906 registra seus fermentados (chucrute, kimchi, picles em salmoura, molho de pimenta, kvass, escabeche) e faz as contas: gramas de sal para uma porcentagem-alvo do peso total, % real de sal vs meta, janela de prontidão em dias ajustada pela temperatura, alerta de pH em torno da linha de acidificação 4,6 e médias/tendências das notas de degustação por lote.

- Herói potes borbulhando, um pote por lote
- Calculadora de sal: gramas para % -alvo de vegetal + água
- Janela de prontidão escalada pela temperatura (jovem / pronto / maduro)
- Alerta de pH: acidificado até 4,6, cautela acima, desconhecido se não medido
- Notas de degustação com média e tendência
- Interface trilíngue EN (padrão) / PT / ES com preferência salva
- CLI + API JSON local, demo offline determinística, gráfico SVG do próprio código

## Interface

![ARA 1906](assets/print.png)

## Gráfico gerado pelo próprio código

![chart](assets/grafico.svg)

## Rodar localmente

Sem dependências externas. Só biblioteca padrão. (Python)

```bash
./bin/ara1906 demo
./bin/ara1906 analyze exemplo/fermentos.json
./bin/ara1906 grafico assets/grafico.svg
./bin/ara1906 serve   # http://127.0.0.1:19060
make check
```

## Demo determinística

```text
ARA 1906 — Fermentation Logbook (demo, 2026-12-18)
reference 2026-12-18 · 4 batches · 3 ready/mature · avg score 8.33 · 0 caution
Sauerkraut jar 1   sauerkraut     day 21  window 15-38d · ready · salt 24.0g = 2.0% (target 2.0%, ok) · pH 3.8 (acidified) · tastings 2 avg 7.75
Dill pickles       brine_pickles  day 10  window 7-20d · ready · salt 63.0g = 3.5% (target 3.5%, ok) · pH 4.1 (acidified) · tastings 1 avg 8.0
Kimchi batch       kimchi         day 4   window 6-24d · young · salt 42.0g = 2.47% (target 2.5%, ok) · pH None (unknown) · tastings 0 avg None
Hot sauce mash     hot_sauce      day 59  window 18-78d · ready · salt 21.0g = 3.0% (target 3.0%, ok) · pH 3.6 (acidified) · tastings 2 avg 9.25
```

## Entrada de exemplo

[`exemplo/fermentos.json`](exemplo/fermentos.json) — dados fictícios e fixos (data de referência 2026-12-18), totalmente offline.

## API local

- `GET /api/health` → `{"ok":true,"agente":"ara1906","porta":19060}`
- `GET /api/demo` → demo result as JSON
- `POST /api/analyze` → same JSON shape as the example file, result as JSON

## Testes

Os testes cobrem o núcleo, a API HTTP e a interface trilíngue (mesmas chaves i18n em EN/PT/ES, seletor de idioma, três READMEs linkados). O `make check` também confere o gráfico byte a byte.

## Privacidade

Local-first: o servidor escuta só em 127.0.0.1, sem rede externa, sem CDN, sem telemetria, sem contas. Seus dados nunca saem desta máquina.

## Limites honestos

Porcentagens de sal, janelas de prontidão e a linha de pH 4,6 são ajuda de planejamento, não garantia de segurança alimentar — este diário não vê, cheira nem testa seu fermentado. Na dúvida, descarte: mofo, viscosidade ou cheiro estranho significam lixo. Siga receita confiável ou a autoridade de segurança alimentar, sobretudo para conservas de baixa acidez ou de prateleira.

## Licença

MIT © 2026 allyxzs
