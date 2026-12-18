"""Deterministic SVG chart: salt % per batch vs target."""


def grafico_svg(res):
    batches = res["batches"]
    maxv = max([max(b["salt_pct"], b["target_salt_pct"]) for b in batches] + [1])
    bw = 620 / max(len(batches), 1)
    bars = []
    for i, b in enumerate(batches):
        x = 70 + i * bw
        bh = (b["salt_pct"] / maxv) * 230
        th = (b["target_salt_pct"] / maxv) * 230
        color = "#f87171" if b["salt_flag"] == "low" else "#fb923c"
        bars.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" rx="6" fill="%s"/>' % (x, 330 - bh, bw * 0.62, bh, color))
        bars.append('<line x1="%.1f" x2="%.1f" y1="%.1f" y2="%.1f" stroke="#facc15" stroke-width="4"/>' % (x - 4, x + bw * 0.62 + 4, 330 - th, 330 - th))
        bars.append('<text x="%.1f" y="356" fill="#c8d6e4" font-size="12" text-anchor="middle">%s</text>' % (x + bw * 0.31, b["name"][:16]))
        bars.append('<text x="%.1f" y="%.1f" fill="#eef4fb" font-size="13" font-weight="bold" text-anchor="middle">%s%%</text>' % (x + bw * 0.31, 318 - bh, b["salt_pct"]))
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 760 390" font-family="sans-serif">'
            '<rect width="760" height="390" fill="#0b1220"/>'
            '<text x="32" y="44" fill="#eef4fb" font-size="24" font-weight="bold">ARA 1906 · salt % per batch (line = target)</text>'
            + "".join(bars) + "</svg>\n")
