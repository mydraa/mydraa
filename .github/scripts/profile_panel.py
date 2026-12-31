"""Compact profile view for the metrics returned by generate_metrics.compute_metrics."""

from html import escape

# Seven rows of five pixels, encoded as hexadecimal row masks.
DIGITS = (
    "0e11131519110e", "040c040404040e", "0e11010204081f", "1e01010e01011e",
    "02060a121f0202", "1f10101e01011e", "0e10101e11110e", "1f010204080808",
    "0e11110e11110e", "0e11110f01010e",
)


def counter(value: int, center: int) -> str:
    digits = str(value)
    scale = min(5, 174 / (6 * len(digits)))
    left = center - (6 * len(digits) - 1) * scale / 2
    path = []
    for i, digit in enumerate(digits):
        for row, bits in enumerate(bytes.fromhex(DIGITS[int(digit)])):
            for col in range(5):
                if bits & (16 >> col):
                    path.append(f"M{i * 6 + col} {row}h1v1h-1Z")
    return (f'<path transform="translate({left:g} 75) scale({scale:g})" '
            f'd="{"".join(path)}"><title>{value}</title></path>')


def render_panel(metrics: dict, *, light: bool) -> str:
    foreground = "#13233c" if light else "#eaf2ff"
    muted = "#394e67" if light else "#bfcee3"
    accent = "#096744" if light else "#72f8be"
    bg = "#f3f7fd" if light else "#121a2b"
    line = "#d1dce9" if light else "#2b3850"
    green = "#12815c" if light else "#42cf97"
    days = metrics["last_30"]
    last = metrics["last_30_total"]
    total = metrics["total_contributions"]
    private = " · incl. private" if metrics["includes_private"] else ""
    caption = f'Last 12 months{private} · {metrics["synced_label"]}'
    parts = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="840" height="528" '
        'viewBox="0 0 840 528" role="img">',
        f'<title>{total} contributions over the last year, {last} in the last 30 days</title>',
        '<style>text {font-family: ui-monospace, Consolas, "Liberation Mono", monospace}</style>',
        f'<rect x="1" y="1" width="838" height="526" rx="12" fill="{bg}" stroke="{line}" stroke-width="1.5"/>',
        f'<text x="26" y="42" font-size="24" font-weight="bold" fill="{accent}">&gt; ACTIVITY</text>',
        f'<text x="811" y="41" font-size="16" text-anchor="end" fill="{muted}">{escape(caption)}</text>',
        f'<g fill="{foreground}" text-anchor="middle" shape-rendering="crispEdges">',
    ]
    for i, (key, label) in enumerate((
        ("total_contributions", "CONTRIBUTIONS"),
        ("active_days", "ACTIVE DAYS"),
        ("best_streak", "BEST STREAK (D)"),
        ("peak_day", "PEAK DAY"),
    )):
        center = 105 + i * 210
        value = metrics[key]["count"] if key == "peak_day" else metrics[key]
        parts.append(counter(value, center))
        parts.append(f'<text x="{center}" y="139" fill="{muted}" font-size="17">{label}</text>')
    parts += [
        '</g>',
        f'<path d="M25 164H815 M210 78V133 M420 78V133 M630 78V133" stroke="{line}" stroke-width="2"/>',
        f'<text x="28" y="201" font-size="21" font-weight="bold" fill="{foreground}">Last 30 days</text>',
        f'<text x="811" y="201" text-anchor="end" font-size="21" fill="{accent}">{last} contributions</text>',
    ]

    # Use a linear axis with four integer intervals, including for quiet months.
    peak = max((d["count"] for d in days), default=0)
    unit = 10 ** max(0, len(str(max(1, (peak + 3) // 4))) - 1)
    step = max(1, (peak + 3) // 4)
    if unit > 1:
        rounding = unit // 2
        step = ((step + rounding - 1) // rounding) * rounding
    left = 72 + 13 * max(0, len(str(4 * step)) - 3)
    pitch = (814 - left) / max(1, len(days))
    for tick in range(5):
        y = 392 - 40 * tick
        parts.append(f'<path d="M{left} {y}H814" stroke="{line}" stroke-width="2"/>')
        parts.append(f'<text x="{left-10}" y="{y+7}" font-size="20" text-anchor="end" fill="{muted}">{tick*step}</text>')

    for i, day in enumerate(days):
        n = day["count"]
        x = left + (i + 0.5) * pitch
        h = 40 * n / step
        y = 392 - h
        color = accent if n == peak else green
        parts.append(f'<g><title>{escape(day["date"])} · {n}</title>')
        if n:
            size = min(18, int((pitch - 2) / (0.61 * len(str(n)))))
            parts.append(f'<rect x="{x-9:.2f}" y="{y:.2f}" width="18" height="{h:.2f}" fill="{color}"/>')
            parts.append(f'<text x="{x:.2f}" y="{y-6:.2f}" text-anchor="middle" font-size="{size}" font-weight="bold" fill="{foreground}">{n}</text>')
        else:
            parts.append(f'<text x="{x:.2f}" y="386" font-size="17" text-anchor="middle" fill="{muted}">0</text>')
        if i in (0, 7, 14, 21, len(days)-1):
            month, date = day["date"].split("-")[1:]
            label = date + " " + "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()[int(month)-1]
            anchor = "start" if not i else "end" if i == len(days)-1 else "middle"
            parts.append(f'<text x="{x:.2f}" y="420" font-size="19" text-anchor="{anchor}" fill="{muted}">{label}</text>')
        parts.append('</g>')

    parts.append(f'<path d="M25 440H815" stroke="{line}" stroke-width="2"/>')
    for i, lang in enumerate(metrics["top_langs"][:5]):
        x = 26 + i * 161
        label = lang["name"]
        if len(label) > 12:
            label = label[:11] + "…"
        parts.append(f'<rect x="{x}" y="460" width="12" height="12" fill="{escape(lang["color"])}"/>')
        parts.append(f'<text x="{x+19}" y="472" font-size="17" fill="{foreground}">{escape(label)}</text>')
        parts.append(f'<text x="{x+19}" y="504" font-size="22" fill="{muted}">{lang["pct"]:.1f}%</text>')
    parts.append('</svg>')
    return "\n".join(parts) + "\n"
