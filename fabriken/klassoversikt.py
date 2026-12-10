"""Lärarverktyg: klassöversikt från elevernas exporterade framstegsfiler.

    python -m fabriken.klassoversikt <mapp med framsteg_*.json>

Skapar ``klassoversikt.html`` (öppnas i webbläsaren) och ``klassoversikt.csv`` (för Excel)
i samma mapp. Finns flera filer från samma elev används den senast exporterade.
"""

import argparse
import csv
import html
import json
import sys
import webbrowser
from pathlib import Path

from .level import available_levels, load_level


def read_exports(folder):
    """Läs alla exportfiler i mappen. Returnerar {namn: export}."""
    students = {}
    for path in sorted(Path(folder).glob("*.json")):
        try:
            with open(path, encoding="utf-8") as f:
                data = json.load(f)
        except (OSError, ValueError):
            continue
        if not isinstance(data, dict) or "fabriken_export" not in data:
            continue
        name = str(data.get("name", path.stem)).strip()
        old = students.get(name)
        if old is None or str(data.get("exported", "")) > str(old.get("exported", "")):
            students[name] = data
    return students


def course_levels():
    """Kursens nivåer (de som hör till ett pass), i ordning: [(id, titel, pass)]."""
    result = []
    for level_id in available_levels():
        try:
            lv = load_level(level_id)
        except Exception:
            continue
        if lv.session is not None:
            result.append((lv.id, lv.title, lv.session))
    return result


def best(export, level_id):
    entry = export.get("levels", {}).get(level_id)
    if not entry:
        return None
    return min(3, int(entry.get("best_stars", 0)))


def toplists(students):
    """Topplistor för nivåer med rekord: {nivå: (rekordnamn, enhet, [(namn, värde), …])}, bäst först."""
    lists = {}
    for name, e in students.items():
        for lid, entry in e.get("levels", {}).items():
            if entry.get("best_score") is None:
                continue
            key = lists.setdefault(lid, [entry.get("score_name", "Rekord"), entry.get("score_unit", ""),
                                         entry.get("lower_is_better", True), []])
            key[3].append((name, entry["best_score"]))
    result = {}
    for lid, (title, unit, lower, rows) in sorted(lists.items()):
        rows.sort(key=lambda r: r[1], reverse=not lower)
        result[lid] = (title, unit, rows)
    return result


def toplists_html(students, titles):
    parts = []
    for lid, (title, unit, rows) in toplists(students).items():
        items = "".join(
            f"<li><b>{html.escape(n)}</b> – {str(v).replace('.', ',')} {html.escape(unit)}</li>" for n, v in rows[:10])
        parts.append(f'<div class="top"><h3>🏆 {html.escape(lid)} {html.escape(titles.get(lid, ""))}</h3>'
                     f'<p>{html.escape(title)}</p><ol>{items}</ol></div>')
    if not parts:
        return ""
    return ('<h2>Topplistor</h2><div class="tops">' + "".join(parts) + "</div>"
            "<style>.tops{display:flex;gap:24px;flex-wrap:wrap}.top{border:1px solid #ddd;padding:8px 18px;"
            "border-radius:8px;min-width:220px}.top h3{margin:6px 0 0}.top p{margin:2px 0 6px}"
            ".top li{margin:3px 0}</style>")


def build(folder):
    folder = Path(folder)
    students = read_exports(folder)
    levels = course_levels()
    known = {lid for lid, _, _ in levels}
    extra = sorted({lid for e in students.values() for lid in e.get("levels", {})} - known)
    levels += [(lid, lid, "övrigt") for lid in extra]  # t.ex. lärarens egna nivåer
    names = sorted(students, key=str.lower)

    # ---- CSV (semikolon och BOM så att svenska Excel öppnar den rätt)
    csv_path = folder / "klassoversikt.csv"
    with open(csv_path, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f, delimiter=";")
        w.writerow(["Elev", "Stjärnor", "Klara nivåer"] + [lid for lid, _, _ in levels] + ["Exporterad"])
        for n in names:
            e = students[n]
            stars = [best(e, lid) for lid, _, _ in levels]
            w.writerow([n, sum(s or 0 for s in stars), sum(1 for s in stars if s)]
                       + ["" if s is None else s for s in stars] + [e.get("exported", "")])

    # ---- HTML
    max_stars = 3 * len(levels)
    sessions = []
    for lid, title, sess in levels:
        if not sessions or sessions[-1][0] != sess:
            sessions.append([sess, 0])
        sessions[-1][1] += 1
    head1 = "".join(f'<th colspan="{n}" class="pass">{"Pass " if s != "övrigt" else ""}{s}</th>'
                    for s, n in sessions)
    head2 = "".join(f'<th title="{html.escape(t)}">{html.escape(lid)}</th>' for lid, t, _ in levels)
    rows = []
    for n in names:
        e = students[n]
        cells = []
        total = 0
        for lid, title, _ in levels:
            s = best(e, lid)
            entry = e.get("levels", {}).get(lid, {})
            tip = html.escape(f"{title}: {entry.get('attempts', 0)} försök") if entry else html.escape(title)
            if s is None:
                cells.append(f'<td class="s-none" title="{tip}">–</td>')
            else:
                total += s
                cells.append(f'<td class="s{s}" title="{tip}">{"★" * s + "☆" * (3 - s)}</td>')
        exported = html.escape(str(e.get("exported", ""))[:16].replace("T", " "))
        rows.append(f'<tr><th class="name">{html.escape(n)}</th><td class="tot">{total}</td>'
                    + "".join(cells) + f'<td class="date">{exported}</td></tr>')
    summary = []
    for lid, _, _ in levels:
        done = sum(1 for n in names if (best(students[n], lid) or 0) > 0)
        pct = round(100 * done / len(names)) if names else 0
        summary.append(f'<td class="sum">{pct}%</td>')
    page = f"""<!DOCTYPE html>
<html lang="sv"><head><meta charset="utf-8"><title>Fabriken – klassöversikt</title>
<style>
body {{ font-family: Segoe UI, Arial, sans-serif; margin: 24px; color: #222; }}
h1 {{ margin: 0 0 4px; }} p {{ color: #555; margin: 0 0 16px; }}
table {{ border-collapse: collapse; font-size: 13px; }}
th, td {{ border: 1px solid #ddd; padding: 4px 6px; text-align: center; white-space: nowrap; }}
th.pass {{ background: #e9f1fb; }} th.name {{ text-align: left; background: #fafafa; }}
td.s3 {{ background: #b9e4c2; }} td.s2 {{ background: #dcf1c8; }} td.s1 {{ background: #fff2b3; }}
td.s0 {{ background: #f7c9c4; }} td.s-none {{ color: #bbb; }}
td.tot {{ font-weight: bold; }} td.sum {{ background: #f3f3f3; font-weight: bold; }} td.date {{ color: #888; }}
.legend span {{ display: inline-block; padding: 2px 8px; margin-right: 6px; border: 1px solid #ddd; }}
</style></head><body>
<h1>Fabriken – klassöversikt</h1>
<p>{len(names)} elever · {len(levels)} nivåer · max {max_stars} stjärnor. Håll musen över en ruta för antal försök.</p>
<p class="legend"><span class="s3" style="background:#b9e4c2">★★★ full pott</span>
<span style="background:#dcf1c8">★★ kantfall klara</span><span style="background:#fff2b3">★ klar</span>
<span style="background:#f7c9c4">☆☆☆ försökt, inte klar</span><span>– inte försökt</span></p>
<table>
<tr><th rowspan="2">Elev</th><th rowspan="2">Stjärnor</th>{head1}<th rowspan="2">Exporterad</th></tr>
<tr>{head2}</tr>
{''.join(rows)}
<tr><th class="name">Klara (minst ★)</th><td></td>{''.join(summary)}<td></td></tr>
</table></body></html>
"""
    html_path = folder / "klassoversikt.html"
    page = page.replace("</body>", toplists_html(students, dict((lid, t) for lid, t, _ in levels)) + "</body>")
    html_path.write_text(page, encoding="utf-8")
    return html_path, csv_path, len(names)


def main(argv=None):
    parser = argparse.ArgumentParser(prog="python -m fabriken.klassoversikt",
                                     description="Klassöversikt från elevernas framstegsfiler.")
    parser.add_argument("mapp", help="mappen med elevernas framsteg_*.json")
    parser.add_argument("--no-open", action="store_true", help="öppna inte webbläsaren")
    args = parser.parse_args(argv)
    if not Path(args.mapp).is_dir():
        print(f"Hittar ingen mapp som heter {args.mapp}")
        return 1
    html_path, csv_path, n = build(args.mapp)
    print(f"{n} elever.\nÖversikt: {html_path}\nFör Excel: {csv_path}")
    if not args.no_open:
        webbrowser.open(html_path.resolve().as_uri())
    return 0


if __name__ == "__main__":
    sys.exit(main())
