#!/usr/bin/env python3
"""Busca y descarga imagenes y audio con licencia libre de Openverse (api.openverse.org).
Solo usa la libreria estandar. Sin clave funciona con limite bajo; con OPENVERSE_CLIENT_ID y
OPENVERSE_CLIENT_SECRET (registro gratuito) pide un token y el limite sube."""
import argparse, json, os, re, sys, time, urllib.parse, urllib.request, urllib.error
from pathlib import Path

API = "https://api.openverse.org/v1"
UA = "openverse-skill/1.0 (agent skill)"
CACHE = Path.home() / ".cache" / "openverse-skill"

def _req(url, data=None, headers=None):
    h = {"User-Agent": UA, **(headers or {})}
    r = urllib.request.Request(url, data=data, headers=h)
    with urllib.request.urlopen(r, timeout=60) as resp:
        return resp.read(), resp.headers

def token():
    cid, sec = os.environ.get("OPENVERSE_CLIENT_ID"), os.environ.get("OPENVERSE_CLIENT_SECRET")
    if not (cid and sec):
        return None
    CACHE.mkdir(parents=True, exist_ok=True)
    f = CACHE / "token.json"
    if f.exists():
        t = json.loads(f.read_text())
        if t.get("expires", 0) > time.time() + 60:
            return t["access_token"]
    body = urllib.parse.urlencode({"grant_type": "client_credentials", "client_id": cid,
                                   "client_secret": sec}).encode()
    raw, _ = _req(f"{API}/auth_tokens/token/", data=body,
                  headers={"Content-Type": "application/x-www-form-urlencoded"})
    t = json.loads(raw)
    t["expires"] = time.time() + int(t.get("expires_in", 3600))
    f.write_text(json.dumps(t)); os.chmod(f, 0o600)
    return t["access_token"]

def search(kind, q, n, license_type, extra):
    params = {"q": q, "page_size": n, **extra}
    if license_type:
        params["license_type"] = license_type
    url = f"{API}/{kind}/?{urllib.parse.urlencode(params)}"
    tok = token()
    try:
        raw, _ = _req(url, headers={"Authorization": f"Bearer {tok}"} if tok else None)
    except urllib.error.HTTPError as e:
        msg = e.read().decode(errors="replace")[:300]
        if e.code == 429:
            sys.exit("Openverse limito las busquedas (HTTP 429). Registra una app gratis y define "
                     "OPENVERSE_CLIENT_ID y OPENVERSE_CLIENT_SECRET, o espera. Detalle: " + msg)
        sys.exit(f"Error HTTP {e.code}: {msg}")
    return json.loads(raw).get("results", [])

def credit(r):
    lic = (r.get("license") or "").upper()
    ver = r.get("license_version") or ""
    lic = "CC0" if lic == "CC0" else ("Dominio publico" if lic == "PDM" else f"CC {lic} {ver}".strip())
    return f'"{r.get("title") or "Sin titulo"}" por {r.get("creator") or "autor desconocido"}, {lic}, via {r.get("source") or r.get("provider")}'

def slug(s):
    return re.sub(r"[^a-z0-9]+", "-", (s or "archivo").lower()).strip("-")[:50] or "archivo"

def download(r, outdir):
    outdir.mkdir(parents=True, exist_ok=True)
    url = r["url"]
    ext = (r.get("filetype") or Path(urllib.parse.urlparse(url).path).suffix.lstrip(".") or "bin").lower()
    dest = outdir / f"{slug(r.get('title'))}-{r['id'][:8]}.{ext}"
    data, _ = _req(url)
    dest.write_bytes(data)
    meta = {k: r.get(k) for k in ("id", "title", "creator", "license", "license_version", "license_url",
                                  "source", "foreign_landing_url", "url", "duration", "width", "height")}
    meta["credito"] = credit(r)
    dest.with_suffix(dest.suffix + ".json").write_text(json.dumps(meta, ensure_ascii=False, indent=2))
    return dest

def main():
    p = argparse.ArgumentParser(description="Openverse: imagenes y audio con licencia libre")
    p.add_argument("tipo", choices=["imagen", "audio"])
    p.add_argument("consulta")
    p.add_argument("-n", type=int, default=10, help="resultados (max 20 sin registro)")
    p.add_argument("--comercial", action="store_true", help="solo licencias que permiten uso comercial")
    p.add_argument("--modificable", action="store_true", help="solo licencias que permiten modificar")
    p.add_argument("--categoria", help="audio: music, sound_effect, podcast...; imagen: photograph, illustration, digitized_artwork")
    p.add_argument("--orientacion", choices=["tall", "wide", "square"], help="imagen: tall = vertical")
    p.add_argument("--max-duracion", type=int, help="audio: segundos maximos")
    p.add_argument("--descargar", type=int, metavar="K", help="descarga los primeros K resultados")
    p.add_argument("--salida", default="openverse", help="carpeta de descarga")
    p.add_argument("--json", action="store_true")
    a = p.parse_args()
    kind = "images" if a.tipo == "imagen" else "audio"
    lt = ",".join(x for x, on in (("commercial", a.comercial), ("modification", a.modificable)) if on)
    extra = {}
    if a.categoria: extra["category"] = a.categoria
    if a.orientacion: extra["aspect_ratio"] = a.orientacion
    if a.max_duracion: extra["length"] = "short" if a.max_duracion <= 240 else "medium"
    res = search(kind, a.consulta, a.n, lt, extra)
    if a.max_duracion:
        res = [r for r in res if not r.get("duration") or r["duration"] / 1000 <= a.max_duracion]
    if a.json:
        print(json.dumps(res, ensure_ascii=False, indent=2))
    else:
        for i, r in enumerate(res, 1):
            dur = f' {r["duration"]/1000:.0f}s' if r.get("duration") else ""
            size = f' {r["width"]}x{r["height"]}' if r.get("width") else ""
            print(f"{i}. {credit(r)}{dur}{size}\n   {r.get('foreign_landing_url')}")
        if not res:
            print("Sin resultados. Prueba otra palabra (en ingles suele dar mas resultados).")
    if a.descargar:
        for r in res[: a.descargar]:
            try:
                print("Descargado:", download(r, Path(a.salida)))
            except Exception as e:
                print("No se pudo descargar", r.get("url"), "-", e)

if __name__ == "__main__":
    main()
