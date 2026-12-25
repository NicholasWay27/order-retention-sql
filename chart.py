"""Write a self-contained figure from the rebuilt analysis."""
from html import escape

INK, TEAL, RUST, GRAY = "#162f46", "#006e69", "#b04c19", "#486175"


def figure(data):
    svg = ['<svg xmlns="http://www.w3.org/2000/svg" width="940" height="470" '
           'viewBox="0 0 940 470" role="img" aria-labelledby="title">',
           '<rect width="940" height="470" rx="14" fill="#f5f8fa"/>']

    def label(x, y, text, size=18, color=INK, weight=400, anchor="start"):
        svg.append(f'<text x="{x:.1f}" y="{y:.1f}" font-family="Arial,sans-serif" '
                   f'font-size="{size}" fill="{color}" font-weight="{weight}" '
                   f'text-anchor="{anchor}">{escape(text)}</text>')

    def line(x, y, x2, y2, color="#cedae2", width=1):
        svg.append(f'<line x1="{x:.1f}" x2="{x2:.1f}" y1="{y:.1f}" y2="{y2:.1f}" '
                   f'stroke="{color}" stroke-width="{width}"/>')

    def dot(x, y, color):
        svg.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="8" fill="{color}" '
                   'stroke="#fff" stroke-width="2"/>')

    svg.append('<title id="title">Observed repeat orders for a fixed cohort</title>')
    label(36, 47, "Reporting too early hides nearly half the returns", 29, INK, 700)
    label(36, 81, "January 2024 cohort   /   3,704 simulated customers   /   30-day repeat orders", 19, GRAY)
    for value in range(0, 31, 10):
        y = 384 - value*8.3
        label(81, y+5, f"{value}%", 17, GRAY, anchor="end")
        line(96, y, 847, y)
    points = [(96+i*25, 384-r["naive_pct"]*8.3) for i, r in enumerate(data)]
    for a, b in zip(points, points[1:]):
        line(*a, *b, TEAL, 4)
    for i, date in [(0, "Jan 31"), (15, "Feb 15"), (30, "Mar 1")]:
        x, y = points[i]
        dot(x, y, TEAL)
        label(x, y-19, f"{data[i]['naive_pct']:.2f}%", 22, INK, 700, "middle")
        label(x, 415, date, 18, INK, 700, "middle")
        share = data[i]["eligible"]/data[i]["starters"]
        label(x, 443, f"{share:.1%} eligible", 16, GRAY, 400, "middle")
    svg.append("</svg>")
    return "\n".join(svg) + "\n"
