#!/usr/bin/env python3
"""
Regenera el dashboard de eventos de IFEMA MADRID.

1. Lee https://www.ifema.es/calendario/todos (todos los eventos, todas las páginas).
2. Saca el código de certamen+edición del nombre de la imagen de cada evento (p. ej. ft27 -> FT27).
3. Consulta la ficha feria de cada código en detalleEventoFF.json.
4. Escribe index.html (dashboard) y data.json a partir de template.html.

Solo usa la biblioteca estándar de Python 3.8+.
Uso:  python update_dashboard.py [--out carpeta]
"""
import argparse
import datetime as dt
import json
import re
import sys
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

BASE = "https://www.ifema.es"
CAL_URL = BASE + "/calendario/todos"
FF_URL = BASE + "/detalleEventoFF.json?idioma=es&codFeria={}"
UA = "Mozilla/5.0 (IFEMA dashboard updater)"
HERE = Path(__file__).resolve().parent


def get(url, retries=3):
    for i in range(retries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept-Language": "es"})
            with urllib.request.urlopen(req, timeout=30) as r:
                return r.read().decode("utf-8")
        except Exception as e:  # noqa: BLE001
            if i == retries - 1:
                raise
            print(f"  reintento {i + 1} para {url}: {e}", file=sys.stderr)
            time.sleep(2 * (i + 1))


def parse_calendar(html):
    """Devuelve la lista de eventos del calendario (la paginación es en el navegador: vienen todos en el HTML)."""
    events, seen = [], set()
    for card in html.split('class="event-card-wrapper')[1:]:
        img = re.search(r'data-src="/img/logo-evento/([^".]+)\.', card)
        if not img:
            continue
        code = img.group(1).upper()
        if code in seen:
            continue
        seen.add(code)
        ld = re.search(r'<script type="application/ld\+json">(.*?)</script>', card, re.S)
        j = {}
        if ld:
            try:
                j = json.loads(ld.group(1))
            except json.JSONDecodeError:
                pass
        attrs = dict(re.findall(r'data-([a-z]+)="([^"]*)"', card[:800]))
        events.append({
            "code": code, "name": (j.get("name") or code).strip(), "url": j.get("url", ""),
            "start": j.get("startDate", ""), "end": j.get("endDate", ""),
            "desc": (j.get("description") or "").strip(),
            "caracter_cal": attrs.get("caracterevento", ""), "categoria_cal": attrs.get("categoriaeventolive", ""),
        })
    total = re.search(r'id="totalresultados".*?<span>(\d+)</span>', html, re.S)
    if total and int(total.group(1)) != len(events):
        print(f"AVISO: la web indica {total.group(1)} eventos y se han extraído {len(events)}", file=sys.stderr)
    return events


def iso(ddmmyyyy, fallback):
    try:
        d, m, y = ddmmyyyy.split("/")
        return f"{y}-{m}-{d}"
    except (ValueError, AttributeError):
        return fallback


CARACTER = {"PROFESIONAL": "Profesional", "PUBLICO": "Público"}


def merge(ev, ff):
    """Combina la ficha feria (preferente) con los datos del calendario (respaldo)."""
    ff = ff or {}
    car_cal = ev["caracter_cal"].split(",")
    car_fb = "Profesional y Público" if "MIXTO" in car_cal else CARACTER.get(car_cal[-1], "—")
    return {
        "code": ff.get("CodFeria") or ev["code"],
        "name": (ff.get("Nombre") or ev["name"]).strip(),
        "url": ff.get("PaginaWeb") or ev["url"],
        "leyenda": (ff.get("Leyenda") or ev["desc"]).strip(),
        "start": iso(ff.get("FechaInicioFormateada"), ev["start"]),
        "end": iso(ff.get("FechaFinFormateada"), ev["end"]),
        "caracter": ff.get("DescCaracterFeria") or car_fb,
        "tipo": ff.get("DescTipoFeria") or "Sin tipo",
        "categoria": ff.get("DescCategoriaTipoEvento") or ev["categoria_cal"].capitalize() or "Sin categoría",
        "lugar": (ff.get("LugarCelebracion") or "IFEMA MADRID").replace("\n", " · "),
        "organizador": ff.get("Organizador") or "—",
        "pabellones": [p.get("DescPabellon", "") for p in ff.get("Pabellones") or []],
        "horario": [{"c": h.get("DescCaracterFeria", ""), "f": h.get("FechaFormateada", ""), "h": h.get("HoraFormateada", "")}
                    for h in ff.get("Horario") or []],
        "ficha_ok": bool(ff),
    }


def fetch_ff(code):
    try:
        return json.loads(get(FF_URL.format(code)))
    except Exception as e:  # noqa: BLE001
        print(f"  sin ficha feria para {code}: {e}", file=sys.stderr)
        return None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=str(HERE / "public"), help="carpeta de salida (por defecto ./public)")
    args = ap.parse_args()
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)

    print("Leyendo calendario…")
    events = parse_calendar(get(CAL_URL))
    if not events:
        sys.exit("ERROR: no se encontraron eventos en el calendario; no se sobrescribe el dashboard.")
    print(f"  {len(events)} eventos: {', '.join(e['code'] for e in events)}")

    print("Consultando fichas feria…")
    with ThreadPoolExecutor(max_workers=6) as pool:
        fichas = list(pool.map(fetch_ff, [e["code"] for e in events]))
    data = [merge(e, f) for e, f in zip(events, fichas)]
    print(f"  {sum(d['ficha_ok'] for d in data)}/{len(data)} fichas obtenidas")

    now = dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")
    payload = json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    html = (HERE / "template.html").read_text(encoding="utf-8")
    html = html.replace("__DATA__", payload).replace("__EXTRACTED__", now)
    (out / "index.html").write_text(html, encoding="utf-8")
    (out / "data.json").write_text(json.dumps({"updated": now, "events": data}, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"Dashboard actualizado: {out / 'index.html'}")


if __name__ == "__main__":
    main()
