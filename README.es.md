<p align="center"><img src="assets/demo.gif" alt="ARA 1906 demo" width="720"></p>

<p align="center"><img src="assets/logo.svg" alt="ARA 1906 logo" width="120"></p>

# ARA 1906 — Diario de Fermentación

**Proporción de sal, ventana de temperatura, alerta de pH y notas de cata para cada vasija — sin conexión.**

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

![CI](https://github.com/allyxzs/ara1906/actions/workflows/ci.yml/badge.svg)

## Qué hace

ARA 1906 registra tus fermentos (chucrut, kimchi, pepinillos en salmuera, salsa picante, kvass, escabeche) y hace las cuentas: gramos de sal para un porcentaje objetivo del peso total, % real de sal vs meta, ventana de preparación en días ajustada por temperatura, alerta de pH en torno a la línea de acidificación 4,6 y medias/tendencias de las notas de cata por lote.

- Héroe vasijas burbujeantes, una por lote
- Calculadora de sal: gramos para % objetivo de vegetal + agua
- Ventana de preparación escalada por temperatura (joven / listo / maduro)
- Alerta de pH: acidificado hasta 4,6, cautela por encima, desconocido si no se mide
- Notas de cata con media y tendencia
- Interfaz trilingüe EN (predeterminado) / PT / ES con preferencia guardada
- CLI + API JSON local, demo sin conexión determinista, gráfico SVG del propio código

## Interfaz

![ARA 1906](assets/print.png)

## Gráfico generado por el propio código

![chart](assets/grafico.svg)

## Ejecutar localmente

Sin dependencias externas. Solo biblioteca estándar. (Python)

```bash
./bin/ara1906 demo
./bin/ara1906 analyze exemplo/fermentos.json
./bin/ara1906 grafico assets/grafico.svg
./bin/ara1906 serve   # http://127.0.0.1:19060
make check
```

## Demo determinista

```text
ARA 1906 — Fermentation Logbook (demo, 2026-12-18)
reference 2026-12-18 · 4 batches · 3 ready/mature · avg score 8.33 · 0 caution
Sauerkraut jar 1   sauerkraut     day 21  window 15-38d · ready · salt 24.0g = 2.0% (target 2.0%, ok) · pH 3.8 (acidified) · tastings 2 avg 7.75
Dill pickles       brine_pickles  day 10  window 7-20d · ready · salt 63.0g = 3.5% (target 3.5%, ok) · pH 4.1 (acidified) · tastings 1 avg 8.0
Kimchi batch       kimchi         day 4   window 6-24d · young · salt 42.0g = 2.47% (target 2.5%, ok) · pH None (unknown) · tastings 0 avg None
Hot sauce mash     hot_sauce      day 59  window 18-78d · ready · salt 21.0g = 3.0% (target 3.0%, ok) · pH 3.6 (acidified) · tastings 2 avg 9.25
```

## Entrada de ejemplo

[`exemplo/fermentos.json`](exemplo/fermentos.json) — datos ficticios y fijos (fecha de referencia 2026-12-18), totalmente sin conexión.

## API local

- `GET /api/health` → `{"ok":true,"agente":"ara1906","porta":19060}`
- `GET /api/demo` → demo result as JSON
- `POST /api/analyze` → same JSON shape as the example file, result as JSON

## Pruebas

Las pruebas cubren el núcleo, la API HTTP y la interfaz trilingüe (mismas claves i18n en EN/PT/ES, selector de idioma, tres README enlazados). `make check` también compara el gráfico byte a byte.

## Privacidad

Local-first: el servidor escucha solo en 127.0.0.1, sin red externa, sin CDN, sin telemetría, sin cuentas. Tus datos nunca salen de esta máquina.

## Límites honestos

Porcentajes de sal, ventanas de preparación y la línea de pH 4,6 son ayuda de planificación, no garantía de seguridad alimentaria — este diario no ve, huele ni prueba tu fermento. Ante la duda, descarta: moho, viscosidad u olores raros significan basura. Sigue una receta confiable o tu autoridad de seguridad alimentaria, sobre todo en conservas de baja acidez o de estante.

## Licencia

MIT © 2026 allyxzs
