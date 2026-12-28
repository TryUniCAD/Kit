from html import escape


def render_bar(area, rows, brand, timestamp, preview):
    states = ("Not completed", "Complete", "Verified")
    counts = [sum(row["State"] == state for row in rows) for state in states]
    total = len(rows)
    summary = " · ".join(f"{state}: {count} ({count / total:.1%})" for state, count in zip(states, counts))
    output = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="800" height="174" viewBox="0 0 800 174" role="img" aria-labelledby="title description">',
        f'<title id="title">{escape(area)} feature progress</title>',
        f'<desc id="description">{escape(summary)}. Updated {escape(timestamp)}. Tracked scopes, not universal CAD support.</desc>',
        '<rect width="800" height="174" rx="12" fill="#ffffff" stroke="#d7dce0"/>',
        '<g font-family="Arial, Helvetica, sans-serif" fill="#172126">',
        f'<text x="24" y="32" font-size="18" font-weight="700">{escape(area)}</text>',
        f'<text x="776" y="32" text-anchor="end" font-size="12">{total} tracked scopes</text>',
        '<defs><clipPath id="bar"><rect x="24" y="52" width="752" height="26" rx="6"/></clipPath>',
        f'<pattern id="pending" width="8" height="8" patternUnits="userSpaceOnUse"><rect width="8" height="8" fill="{brand}" fill-opacity="0.24"/><path d="M0 8L8 0" stroke="{brand}" stroke-opacity="0.45"/></pattern></defs>',
        '<g clip-path="url(#bar)">',
    ]
    position = 24.0
    colors = ("#e5e9ec", "url(#pending)", brand)
    for count, color in zip(counts, colors):
        width = 752 * count / total
        output.append(f'<rect x="{position:.4f}" y="52" width="{width:.4f}" height="26" fill="{color}"/>')
        position += width
    output.append('</g>')
    for index, (state, count, color) in enumerate(zip(states, counts, colors)):
        left = 24 + index * 252
        output.extend([
            f'<rect x="{left}" y="96" width="10" height="10" rx="2" fill="{color}"/>',
            f'<text x="{left + 17}" y="106" font-size="12">{state} · {count} ({count / total:.1%})</text>',
        ])
    label = "Preview snapshot" if preview else "Updated"
    output.extend([
        f'<text x="24" y="134" font-size="11" fill="#4d5b63">{label} {escape(timestamp)} · Complete awaits full verification</text>',
        '<text x="24" y="154" font-size="11" fill="#4d5b63">Feature inventory progress · bounded deliveries do not verify their parent feature</text>',
        '</g></svg>\n',
    ])
    return "\n".join(output)
