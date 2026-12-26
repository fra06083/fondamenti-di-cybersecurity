#!/usr/bin/env python3
"""Genera il sito statico da pubblicare su GitHub Pages a partire dai PDF compilati."""
from __future__ import annotations

import html
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "_site"


def format_date(iso: str) -> str:
    y, m, d = iso.split("-")
    return f"{d}/{m}/{y}"


def main() -> None:
    out = OUT
    if out.exists():
        shutil.rmtree(out)
    out.mkdir(parents=True)

    exam_dirs = sorted(
        (p for p in (ROOT / "prove" / "scritti").iterdir() if p.is_dir()),
        key=lambda p: p.name,
        reverse=True,
    )

    rows = []
    for d in exam_dirs:
        name = d.name
        dest = out / "prove" / "scritti" / name
        dest.mkdir(parents=True, exist_ok=True)
        links = []
        for key, label in (("testo", "Testo"), ("soluzione", "Soluzione")):
            pdf = d / f"{key}.pdf"
            tex = d / f"{key}.tex"
            if pdf.exists():
                shutil.copy2(pdf, dest / pdf.name)
                links.append(f'<a class="btn pdf" href="prove/scritti/{name}/{key}.pdf">{label} PDF</a>')
            if tex.exists():
                shutil.copy2(tex, dest / tex.name)
                links.append(f'<a class="btn tex" href="prove/scritti/{name}/{key}.tex">{label} LaTeX</a>')
        rows.append(
            f'<tr><td class="date">{html.escape(format_date(name))}</td>'
            f'<td class="links">{" ".join(links)}</td></tr>'
        )

    laboratorio_link = ""
    lab_pdf = ROOT / "laboratorio" / "laboratorio.pdf"
    if lab_pdf.exists():
        lab_dest = out / "laboratorio"
        lab_dest.mkdir(parents=True, exist_ok=True)
        shutil.copy2(lab_pdf, lab_dest / "laboratorio.pdf")
        laboratorio_link = '<a class="btn pdf" href="laboratorio/laboratorio.pdf">Laboratorio completo (PDF)</a>'
    lab_tex = ROOT / "laboratorio" / "laboratorio.tex"
    if lab_tex.exists():
        shutil.copy2(lab_tex, out / "laboratorio" / "laboratorio.tex")
        laboratorio_link += ' <a class="btn tex" href="laboratorio/laboratorio.tex">Laboratorio (LaTeX)</a>'

    raccolte = []
    for fn, label in (
        ("raccolta-completa.pdf", "Raccolta completa (laboratorio + esami + soluzioni)"),
        ("raccolta-testi.pdf", "Raccolta completa dei testi"),
        ("raccolta-soluzioni.pdf", "Raccolta completa delle soluzioni"),
    ):
        src = ROOT / "prove" / fn
        if src.exists():
            shutil.copy2(src, out / fn)
            raccolte.append(f'<a class="btn pdf" href="{fn}">{label} (PDF)</a>')

    page = f"""<!doctype html>
<html lang="it">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Fondamenti di Cybersecurity — Esami in LaTeX</title>
<style>
:root {{ --bg:#f7f5f2; --card:#fff; --ink:#1d1d1f; --muted:#666; --red:#8f1419; --line:#e4ded6; }}
* {{ box-sizing:border-box; }}
body {{ margin:0; font-family: system-ui, -apple-system, "Segoe UI", Roboto, sans-serif; background:var(--bg); color:var(--ink); line-height:1.5; }}
header {{ background:linear-gradient(135deg,#8f1419,#4e0b0e); color:#fff; padding:2.6rem 1.2rem; }}
header .wrap {{ max-width:960px; margin:0 auto; }}
header h1 {{ margin:0 0 .3rem; font-size:1.9rem; }}
header p {{ margin:.2rem 0; opacity:.92; }}
main {{ max-width:960px; margin:1.8rem auto; padding:0 1rem 3rem; }}
.card {{ background:var(--card); border:1px solid var(--line); border-radius:14px; padding:1.2rem 1.4rem; margin:1rem 0; box-shadow:0 2px 10px rgba(0,0,0,.04); }}
h2 {{ font-size:1.25rem; margin:.2rem 0 .8rem; }}
table {{ width:100%; border-collapse:collapse; }}
td {{ padding:.7rem .4rem; border-bottom:1px solid var(--line); vertical-align:middle; }}
tr:last-child td {{ border-bottom:0; }}
.date {{ font-weight:600; white-space:nowrap; font-variant-numeric:tabular-nums; }}
.links {{ display:flex; flex-wrap:wrap; gap:.4rem; }}
.btn {{ display:inline-block; text-decoration:none; padding:.32rem .65rem; border-radius:8px; font-size:.86rem; border:1px solid var(--line); color:var(--ink); background:#faf8f5; }}
.btn.pdf {{ background:#8f1419; color:#fff; border-color:#8f1419; }}
.btn:hover {{ filter:brightness(1.08); }}
.muted {{ color:var(--muted); font-size:.93rem; }}
footer {{ text-align:center; color:var(--muted); padding:1rem; font-size:.85rem; }}
code {{ background:#f1eee9; padding:.1rem .3rem; border-radius:4px; }}
@media (max-width:620px) {{ .date {{ white-space:normal; }} table, tbody, tr, td {{ display:block; width:100%; }} tr {{ border-bottom:1px solid var(--line); padding:.4rem 0; }} td {{ border:0; padding:.25rem .1rem; }} }}
</style>
</head>
<body>
<header>
  <div class="wrap">
    <h1>Fondamenti di Cybersecurity</h1>
    <p>Prove scritte 2023 → 2026 trascritte in LaTeX, con soluzioni in italiano.</p>
    <p>Università di Bologna · corso 76110 · repository <a style="color:#fff" href="https://github.com/fra06083/fondamenti-di-cybersecurity">fra06083/fondamenti-di-cybersecurity</a></p>
  </div>
</header>
<main>
  <div class="card">
    <h2>Laboratorio</h2>
    <div class="links">{laboratorio_link if laboratorio_link else '<span class="muted">Il PDF di laboratorio viene generato dalla build.</span>'}</div>
  </div>
  <div class="card">
    <h2>Raccolte complete</h2>
    <div class="links">{' '.join(raccolte) if raccolte else '<span class="muted">Le raccolte PDF vengono generate dalla build.</span>'}</div>
  </div>
  <div class="card">
    <h2>Esami scritti</h2>
    <table>
      <tbody>
        {''.join(rows) if rows else '<tr><td class="muted">Nessun PDF trovato.</td></tr>'}
      </tbody>
    </table>
  </div>
  <div class="card">
    <h2>Come ricompilare</h2>
    <p class="muted">I PDF vengono compilati automaticamente da GitHub Actions con Tectonic a ogni push su <code>main</code>. Per compilare in locale: <code>./scripts/build.sh /percorso/tectonic</code> oppure <code>make</code>.</p>
    <p class="muted">I sorgenti LaTeX, il materiale del corso e le istruzioni complete sono nel <a href="https://github.com/fra06083/fondamenti-di-cybersecurity">repository GitHub</a>.</p>
  </div>
</main>
<footer>Materiale didattico non ufficiale, raccolto a scopo di studio</footer>
</body>
</html>
"""
    (out / "index.html").write_text(page, encoding="utf-8")
    (out / ".nojekyll").write_text("", encoding="utf-8")
    print(f"Sito generato in {out}")


if __name__ == "__main__":
    main()
