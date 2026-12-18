"""grafico.py — deterministic SVG bar chart from analysis chart data."""


def grafico_svg(bars, title):
    row_h, width = 44, 720
    height = 70 + len(bars) * row_h
    peak = max([1] + [b["value"] for b in bars])
    rows = []
    for i, b in enumerate(bars):
        y = 56 + i * row_h
        wdt = round(380 * b["value"] / peak)
        label = str(b["label"]).replace("&", "&amp;").replace("<", "&lt;")
        rows.append(
            f'<text x="24" y="{y + 16}" fill="#c7d3ea" font-size="15">{label}</text>'
            f'<rect x="250" y="{y}" width="380" height="20" rx="10" fill="#26324d"/>'
            f'<rect x="250" y="{y}" width="{wdt}" height="20" rx="10" fill="#a3e635"/>'
            f'<text x="642" y="{y + 16}" fill="#eef3ff" font-size="15" font-weight="bold">{b["value"]}</text>')
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}">'
            f'<rect width="{width}" height="{height}" rx="18" fill="#0d1322"/>'
            f'<text x="24" y="34" fill="#eef3ff" font-size="19" font-weight="bold">{title}</text>'
            + "".join(rows) + "</svg>\n")
