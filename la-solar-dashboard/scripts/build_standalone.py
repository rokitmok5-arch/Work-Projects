"""Build a self-contained web page from the Claude dashboard source.

Usage: python build_standalone.py <dashboard.html> <data folder> <d3.min.js> <output.html>

The dashboard source expects Claude's dashboard runtime to supply `dash`, `d3`
and the theme. This puts small stand-ins for all three, plus the data, in the page.
"""
import json
import sys
from pathlib import Path

src, data_dir, d3_path, out = map(Path, sys.argv[1:5])
page = src.read_text(encoding="utf-8")
d3 = d3_path.read_text(encoding="utf-8")
assert "</script" not in d3.lower()


def rows(name):
    return json.loads((data_dir / name).read_text(encoding="utf-8"))["rows"]


data = json.dumps(
    {"monthly": rows("monthly_sun_and_solar.json"), "tilt": rows("tilt_simulation_offpeak.json")},
    ensure_ascii=False, separators=(",", ":"),
).replace("<", "\\u003c")

THEME = """
:root { color-scheme: light;
  --color-fg: #191919; --color-fg-muted: #555; --color-panel: #fff; --color-border-line: #e5e5e0; --color-bad: #d23c32;
  --font-anthropic-sans: system-ui, "Segoe UI", Roboto, sans-serif; --font-anthropic-serif: Georgia, serif;
  --cds-font-size-caption: 12px; --cds-font-size-body: 14px; --cds-font-size-heading: 16px; --cds-font-size-title: 28px; --cds-font-weight-medium: 600;
  --cds-gap-xs: 4px; --cds-gap-sm: 8px; --cds-gap-md: 16px; --cds-gap-lg: 24px;
  --cds-pad-xs: 4px; --cds-pad-sm: 8px; --cds-pad-md: 12px; --cds-pad-lg: 16px; --cds-radius: 8px;
  --cds-chart-grid: #ececec; --cds-chart-axis: #bbb; --cds-chart-reference: #888; --cds-text-secondary: #666;
  --cds-surface-popover: #fff; --cds-border: #ddd; --cds-shadow-popover: 0 2px 8px rgba(0,0,0,.15); }
body { margin: 0; background: #fafaf7; line-height: 1.45; }
main { max-width: 1200px; margin: 0 auto; padding: 24px 16px; }
"""

RUNTIME = """
(() => {
  const store = JSON.parse(document.getElementById('dash-data').textContent);
  const calcs = {}, draws = {};
  window.dash = {
    data: (id) => ({ status: 'ok', data: calcs[id] ? calcs[id].fn(...calcs[id].inputs.map((i) => dash.data(i).data)) : store[id] }),
    calc: (id, o) => { calcs[id] = o; },
    draw: (name, fn) => { draws[name] = fn; }
  };
  const run = () => document.querySelectorAll('[data-draw]').forEach((el) => {
    try { draws[el.dataset.draw](el); } catch (e) { console.error(el.dataset.draw, e); }
  });
  document.addEventListener('DOMContentLoaded', run);
  let width = innerWidth, timer;
  addEventListener('resize', () => {
    if (innerWidth === width) return;
    width = innerWidth; clearTimeout(timer); timer = setTimeout(run, 100);
  });
})();
"""

html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Sun angle and solar output by month: Los Angeles</title>
<style>{THEME}</style>
<script>{d3}</script>
<script type="application/json" id="dash-data">{data}</script>
<script>{RUNTIME}</script>
</head>
<body>
<main>
{page}
</main>
</body>
</html>
"""
out.write_text(html, encoding="utf-8", newline="\n")
print(f"wrote {out} ({out.stat().st_size / 1024:.0f} KB)")
