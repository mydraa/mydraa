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
        '<svg xmlns="http://www.w3.org/2000/svg" width="840" height="370" '
        'viewBox="0 0 840 370" role="img">',
        f'<title>{total} contributions over the last year, {last} in the last 30 days</title>',
        '<style>text {font-family: ui-monospace, Consolas, "Liberation Mono", monospace}</style>',
        f'<rect x="1" y="1" width="838" height="368" rx="12" fill="{bg}" stroke="{line}" stroke-width="1.5"/>',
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
        f'<path d="M25 164H815 M536 188V346 M210 78V133 M420 78V133 M630 78V133" stroke="{line}" stroke-width="2"/>',
        f'<text x="28" y="201" font-size="18" font-weight="bold" fill="{foreground}">Last 30 days</text>',
        f'<text x="506" y="201" text-anchor="end" font-size="17" fill="{accent}">{last} contributions</text>',
        f'<text x="565" y="201" font-size="18" font-weight="bold" fill="{foreground}">Top languages</text>',
    ]

    # Each column represents one day. The tallest column is the month's peak.
    peak = max((d["count"] for d in days), default=0) or 1
    parts.append(f'<pattern id="grid" patternUnits="userSpaceOnUse" x="28" y="219" width="16" height="14">'
                 f'<rect width="13" height="11" fill="{line}"/></pattern>')
    parts.append('<rect x="28" y="219" width="480" height="98" fill="url(#grid)"/>')
    for col, day in enumerate(days):
        n = day["count"]
        count = max(1, round(7 * n / peak)) if n else 0
        parts.append(f'<g><title>{escape(day["date"])} · {n}</title>')
        for row in range(count):
            color = accent if row == count - 1 else green
            parts.append(f'<rect x="{28 + col * 16}" y="{303 - row * 14}" width="13" height="11" fill="{color}"/>')
        parts.append('</g>')
    if days:
        parts.append(f'<text x="28" y="343" font-size="15" fill="{muted}">{escape(days[0]["date"])}</text>')
        parts.append(f'<text x="506" y="343" text-anchor="end" font-size="15" fill="{muted}">{escape(days[-1]["date"])}</text>')

    for i, lang in enumerate(metrics["top_langs"][:5]):
        y = 231 + i * 28
        label = lang["name"]
        if len(label) > 15:
            label = label[:14] + "…"
        parts.append(f'<rect x="566" y="{y - 12}" width="12" height="12" fill="{escape(lang["color"])}"/>')
        parts.append(f'<text x="590" y="{y}" font-size="17" fill="{foreground}">{escape(label)}</text>')
        parts.append(f'<text x="811" y="{y}" text-anchor="end" font-size="17" fill="{muted}">{lang["pct"]:.1f}%</text>')
    parts.append('</svg>')
    return "\n".join(parts) + "\n"
