# Genera <código>/index.html para cada revendedora activa: el catálogo completo
# con su nombre, frase y foto en la vista previa del enlace. Así el enlace queda
# .../moda/ana/ y si borran "ana/" la página no muestra precios.
import csv, html, json, io, os, re, shutil, urllib.parse, urllib.request
SHEET = "1aMCuSxiBWLtFtxgjPlPUNjTWndZ0kFtvvF9T7qGG7VQ"
REPO = os.environ.get("GITHUB_REPOSITORY", "siganprobando/moda").split("/")
BASE = f"https://{REPO[0]}.github.io/{REPO[1]}/"
RESERVADAS = {"admin", "img", "revendedora", "tools", "t", "mock", "gas", "assets"}
def hoja(n):
    u = f"https://docs.google.com/spreadsheets/d/{SHEET}/gviz/tq?tqx=out:csv&headers=1&sheet={urllib.parse.quote(n)}"
    return list(csv.reader(io.StringIO(urllib.request.urlopen(u, timeout=30).read().decode("utf-8"))))[1:]
def foto(u):
    m = re.search(r"(?:/d/|[?&]id=)([\w-]{20,})", u or "")
    return f"https://lh3.googleusercontent.com/d/{m.group(1)}=w1200" if m else (u if (u or "").startswith("http") else "")
plantilla = open("index.html", encoding="utf-8").read()
cfg = {str(r[0]).strip().lower(): r[1] for r in hoja("Config") if len(r) > 1}
banner = foto(cfg.get("portada", ""))
viejas = open("tiendas.txt").read().split() if os.path.exists("tiendas.txt") else []
for v in viejas + ["t"]:
    if v not in RESERVADAS - {"t"} and re.fullmatch(r"[a-z0-9-]{1,30}", v): shutil.rmtree(v, ignore_errors=True)
hechas = []
e = lambda x: html.escape(x, quote=True)
for r in hoja("Revendedoras"):
    r += [""] * 8
    cod = r[0].strip().lower()
    if cod in RESERVADAS or not re.fullmatch(r"[a-z0-9-]{2,30}", cod) or r[4].strip().upper() not in ("TRUE", "SI", "SÍ", "1", "VERDADERO"): continue
    nom = r[1].strip() or "Mi tienda"; fr = r[5].strip() or "Mira mi catálogo y haz tu pedido aquí"
    img = foto(r[7]) or foto(r[2]) or banner
    cab = (f'<base href="../">\n<script>window.RV_CODE = "{cod}";</script>\n'
           f'<meta property="og:type" content="website"><meta property="og:site_name" content="{e(nom)}">\n'
           f'<meta property="og:title" content="{e(nom)}"><meta property="og:description" content="{e(fr)}">\n'
           f'<meta property="og:url" content="{BASE}{cod}/">' + (f'<meta property="og:image" content="{e(img)}">' if img else "") +
           '\n<meta name="twitter:card" content="summary_large_image">\n')
    s = plantilla.replace('<meta charset="UTF-8">', '<meta charset="UTF-8">\n' + cab, 1)
    s = re.sub(r"<title>.*?</title>", f"<title>{e(nom)}</title>", s, 1)
    s = re.sub(r'<meta name="description" content="[^"]*">', f'<meta name="description" content="{e(fr)}">', s, 1)
    s = s.replace('href="manifest.json?v=ss2"', f'href="{cod}/manifest.json?v=ss2"', 1)
    os.makedirs(cod, exist_ok=True); open(f"{cod}/index.html", "w", encoding="utf-8").write(s)
    logo = foto(r[2]).replace("=w1200", "=s512") if foto(r[2]) else ""
    icons = ([{"src": logo, "sizes": "512x512", "type": "image/jpeg", "purpose": "any"}] if logo else []) + [
        {"src": "../ss-icon-192.png", "sizes": "192x192", "type": "image/png", "purpose": "any"},
        {"src": "../ss-icon-512.png", "sizes": "512x512", "type": "image/png", "purpose": "any"}]
    json.dump({"name": nom, "short_name": nom[:12], "start_url": "./", "scope": "./", "id": f"./?tienda={cod}", "display": "standalone",
               "background_color": "#0d0f12", "theme_color": "#0d0f12", "lang": "es-VE", "icons": icons}, open(f"{cod}/manifest.json", "w", encoding="utf-8"), ensure_ascii=False)
    hechas.append(cod); print("ok", cod, nom)
open("tiendas.txt", "w").write("\n".join(hechas) + "\n")
