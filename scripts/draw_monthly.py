"""Render the monthly coverage gap from the published aggregates."""
import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
with (ROOT / "data/monthly-coverage.csv").open(newline="", encoding="utf-8") as handle:
    rows = list(csv.DictReader(handle))
assert len(rows) == 12
values = [(r["month"], 100 * (float(r["anchor_coverage"]) - float(r["nodes_coverage"])))
          for r in rows]
assert all(0 < delta < 16 for _, delta in values)

svg = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 780 455" role="img" aria-labelledby="t d">',
       '<title id="t">Monthly coverage improvement</title>',
       '<desc id="d">Coverage gained over ranking by requested nodes, in percentage points, April 2022 through March 2023. All 12 months were positive.</desc>',
       '<rect width="780" height="455" rx="12" fill="#f3f7f6"/>',
       '<g font-family="Helvetica, Arial, sans-serif">',
       '<text x="38" y="37" font-size="22" font-weight="bold" fill="#102b2a">How much more did the history score cover?</text>',
       '<text x="38" y="60" font-size="13" fill="#395653">Coverage gained over ranking by requested nodes  ·  percentage points</text>']
def x_axis(delta):
    return 123 + delta * 34

for ticks in (0, 4, 8, 12, 16):
    x = x_axis(ticks)
    svg.append(f'<line x1="{x}" y1="100" x2="{x}" y2="397" stroke="#cadad6"/>')
    svg.append(f'<text x="{x}" y="91" text-anchor="middle" font-size="12" fill="#395653">{ticks}</text>')
for i, (month, delta) in enumerate(values):
    y = 104 + i * 24
    if month == "2023-01":
        svg.append(f'<line x1="38" y1="{y - 3}" x2="730" y2="{y - 3}" stroke="#cadad6"/>')
    svg.append(f'<text x="38" y="{y + 13}" font-size="13" fill="#233f3c">{month}</text>')
    svg.append(f'<rect x="123" y="{y}" width="{delta * 34:.2f}" height="17" rx="3" fill="#28786d"/>')
    svg.append(f'<text x="{x_axis(delta) + 9:.2f}" y="{y + 13}" font-size="13" fill="#102b2a">+{delta:.2f}</text>')
svg += ['<text x="38" y="429" font-size="13" fill="#395653">Frozen replay · April 2022–March 2023 · pooled difference +8.06 pp</text>',
        '</g></svg>']
(ROOT / "figures/monthly-coverage.svg").write_text("\n".join(svg) + "\n", encoding="utf-8")
