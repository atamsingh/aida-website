#!/usr/bin/env python3
"""Charts and diagrams for blog posts.

A post asks for a visual with an empty placeholder on its own line:

    <figure data-visual="SLUG-1"></figure>

and the visual itself is a small JSON file, posts/visuals/SLUG-1.json. build.py swaps the
placeholder for the rendered figure (HTML and CSS, no images, no scripts), and the
plain-text version of the post gets the same data as a Markdown table or list.
The posts never contain hand-written chart markup, so a post cannot smuggle in
scripts or remote content, and every number in a chart comes from a data file that
tools/check_site.py validates against the post and its source.

Two kinds of visual:

chart: horizontal bars, one to three series, from ONE source the post links to.
  {"type": "chart", "title": "...", "alt": "...", "caption": "...", "unit": "%",
   "categories": ["Q3 2024", "Q3 2025", "Q3 2026"],
   "series": [{"name": "Plan to use AI", "values": [10.6, 14.5, 25.2]}],
   "source": {"name": "Statistics Canada, ...", "url": "https://..."}}
  unit: "%", "$", "hours", "people", "" (a plain count) or another short word.
  Every value must appear on the source page exactly as written (checked with
  --fetch-sources), so copy numbers exactly as the source prints them.

diagram: three to six steps of a process, left to right (stacked on phones).
  {"type": "diagram", "title": "...", "alt": "...", "caption": "...",
   "steps": [{"label": "AI reads the invoice", "note": "Pulls out supplier, date and total"},
             {"label": "A person checks", "note": "Only totals over the limit", "person": true}]}
  "person": true marks a step a person does. A diagram holds no numbers: anything
  that needs a figure belongs in a chart with a source.
"""
import html
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
VISUALS = ROOT / "posts" / "visuals"
PLACEHOLDER = re.compile(r'<figure data-visual="([a-z0-9-]+)"></figure>')
MAX_PER_POST = 2


def load(vid):
    return json.loads((VISUALS / f"{vid}.json").read_text(encoding="utf-8"))


def ids_in(body):
    return PLACEHOLDER.findall(body)


def fmt(v):
    """A number as the source would print it: 10.6, 25, 1,203."""
    if float(v).is_integer():
        return f"{int(v):,}"
    return f"{v:,}"


def with_unit(v, unit):
    n = fmt(v)
    if unit == "%":
        return n + "%"
    if unit == "$":
        return "$" + n
    return f"{n} {unit}".strip()


# ------------------------------------------------------------------ validation
def problems(vid, spec, body=None):
    """Everything wrong with one visual. body: the post fragment it sits in."""
    out = []
    p = lambda msg: out.append(f"visual {vid}: {msg}")
    texts = []
    for key in ("title", "alt", "caption"):
        v = spec.get(key)
        if not isinstance(v, str) or not v.strip():
            p(f"missing {key}")
        else:
            texts.append(v)
    if len(spec.get("title", "")) > 90:
        p("title over 90 characters")
    if len(spec.get("caption", "")) > 220:
        p("caption over 220 characters")
    if len(spec.get("alt", "")) < 40:
        p("alt text under 40 characters: describe what the visual shows and its main point")
    kind = spec.get("type")
    if kind == "chart":
        cats, series = spec.get("categories"), spec.get("series")
        if not isinstance(cats, list) or not 2 <= len(cats) <= 8:
            p("needs 2 to 8 categories")
            cats = []
        if not isinstance(series, list) or not 1 <= len(series) <= 3:
            p("needs 1 to 3 series")
            series = []
        texts += [str(c) for c in cats]
        for c in cats:
            if len(str(c)) > 40:
                p(f"category label over 40 characters: {c}")
        for s in series:
            texts.append(str(s.get("name", "")))
            if not s.get("name"):
                p("a series has no name")
            vals = s.get("values")
            if not isinstance(vals, list) or len(vals) != len(cats):
                p(f"series {s.get('name')!r} needs one value per category")
            elif not all(isinstance(v, (int, float)) and not isinstance(v, bool) and v >= 0 for v in vals):
                p(f"series {s.get('name')!r} has a value that is not a number of zero or more")
            elif spec.get("unit") == "%" and any(v > 100 for v in vals):
                p(f"series {s.get('name')!r} has a percentage over 100")
        unit = spec.get("unit")
        if not isinstance(unit, str) or len(unit) > 12:
            p("unit must be a short word, '%', '$' or ''")
        src = spec.get("source") or {}
        if not src.get("name") or not str(src.get("url", "")).startswith("https://"):
            p("needs source.name and an https source.url")
        elif body is not None and f'href="{src["url"]}"' not in body:
            p("its source.url is not linked in the post text; link it where the numbers are discussed")
        texts.append(str(src.get("name", "")))
    elif kind == "diagram":
        steps = spec.get("steps")
        if not isinstance(steps, list) or not 3 <= len(steps) <= 6:
            p("needs 3 to 6 steps")
            steps = []
        for st in steps:
            label, note = str(st.get("label", "")), str(st.get("note", ""))
            texts += [label, note]
            if not label or len(label) > 32:
                p(f"step label must be 1 to 32 characters: {label!r}")
            if len(note) > 80:
                p(f"step note over 80 characters: {note!r}")
        for t in [str(st.get("label", "")) + " " + str(st.get("note", "")) for st in steps]:
            if re.search(r"\d", t):
                p(f"a diagram step contains a number ({t.strip()!r}); put figures in a sourced chart instead")
    else:
        p('type must be "chart" or "diagram"')
    for t in texts:
        if re.search(r"[<>]", t):
            p(f"text may not contain < or >: {t!r}")
        if re.search("[—–]", t):
            p(f"contains an em or en dash: {t!r}")
    return out


# ------------------------------------------------------------------ rendering
def e(s):
    return html.escape(str(s), quote=True)


def chart_html(spec):
    unit, cats, series = spec.get("unit", ""), spec["categories"], spec["series"]
    top = max(max(s["values"]) for s in series) or 1
    scale = 100 / (top * 1.08)
    legend = ""
    if len(series) > 1:
        legend = '\n      <ul class="viz-legend" aria-hidden="true">' + "".join(
            f'<li><span class="viz-key viz-s{i}"></span>{e(s["name"])}</li>' for i, s in enumerate(series)) + "</ul>"
    rows = []
    for ci, cat in enumerate(cats):
        bars = "".join(
            f'<span class="viz-bar viz-s{si}" style="--w:{s["values"][ci] * scale:.1f}%">'
            f'<span class="viz-val">{e(with_unit(s["values"][ci], unit))}</span></span>'
            for si, s in enumerate(series))
        rows.append(f'        <div class="viz-row"><span class="viz-cat">{e(cat)}</span><span class="viz-bars">{bars}</span></div>')
    src = spec["source"]
    return f"""<figure class="viz viz-chart">
      <p class="viz-title">{e(spec["title"])}</p>{legend}
      <div class="viz-rows" role="img" aria-label="{e(spec["alt"])}">
{chr(10).join(rows)}
      </div>
      <figcaption>{e(spec["caption"])} <span class="viz-source">Source: <a href="{e(src["url"])}" target="_blank" rel="noopener">{e(src["name"])}</a></span></figcaption>
    </figure>"""


def diagram_html(spec):
    steps = []
    for i, st in enumerate(spec["steps"], 1):
        person = st.get("person")
        badge = '<span class="viz-badge">A person</span>' if person else ""
        note = f'<span class="viz-note">{e(st["note"])}</span>' if st.get("note") else ""
        steps.append(f'        <li class="viz-step{" viz-person" if person else ""}">{badge}'
                     f'<span class="viz-num">{i}</span><strong>{e(st["label"])}</strong>{note}</li>')
    return f"""<figure class="viz viz-diagram">
      <p class="viz-title">{e(spec["title"])}</p>
      <ol class="viz-steps" aria-label="{e(spec["alt"])}" style="--n:{len(steps)}">
{chr(10).join(steps)}
      </ol>
      <figcaption>{e(spec["caption"])}</figcaption>
    </figure>"""


def render(vid):
    spec = load(vid)
    return chart_html(spec) if spec["type"] == "chart" else diagram_html(spec)


def expand(body):
    """Post fragment with every placeholder replaced by its figure."""
    return PLACEHOLDER.sub(lambda m: render(m.group(1)), body)


# ------------------------------------------------------------------ plain text
def markdown(vid):
    spec = load(vid)
    if spec["type"] == "chart":
        unit, series = spec.get("unit", ""), spec["series"]
        head = "| | " + " | ".join(s["name"] for s in series) + " |"
        rule = "|---|" + "---|" * len(series)
        rows = [f"| {c} | " + " | ".join(with_unit(s["values"][i], unit) for s in series) + " |"
                for i, c in enumerate(spec["categories"])]
        src = spec["source"]
        return "\n".join([f"**Chart: {spec['title']}.** {spec['caption']}", "", head, rule, *rows, "",
                          f"Source: [{src['name']}]({src['url']})"])
    steps = [f"{i}. {s['label']}" + (f": {s['note']}" if s.get("note") else "") + (" (done by a person)" if s.get("person") else "")
             for i, s in enumerate(spec["steps"], 1)]
    return "\n".join([f"**Diagram: {spec['title']}.** {spec['caption']}", "", *steps])


def expand_md(body):
    """Placeholders as Markdown, wrapped in <p> so html_to_md keeps them as blocks."""
    return PLACEHOLDER.sub(lambda m: "<p>@@VISUAL:" + m.group(1) + "@@</p>", body)


def finish_md(md):
    return re.sub(r"@@VISUAL:([a-z0-9-]+)@@", lambda m: markdown(m.group(1)), md)
