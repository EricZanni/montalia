"""Podcast automático: mira qué libros, personas y lugares se nombran y baja una imagen de cada uno. Uso: buscar.py carpeta_del_proyecto
Los nombres se detectan aquí, con las mayúsculas y las palabras de alrededor. Fuera solo se manda lo que parece un nombre o un título:
a Wikipedia y Wikidata para saber qué es, a Wikimedia Commons para la foto y a Open Library para la portada. Nunca el audio ni el texto entero.
Va de una en una y despacio, como piden esas webs. Por cada imagen escribe una línea «+{datos}»."""
import gzip, html, json, re, secrets, sys, time, urllib.error, urllib.parse, urllib.request
from pathlib import Path
from base import lee, llano
from imagenes import guarda
from nombres import APOSTROFO
from puntos import repasa

AGENTE = "podcast-image-finder/1.0 (desktop app)"
MAXIMO = {"libro": 40, "persona": 50, "lugar": 50, "obra": 20}
UNE = set("de del la las los el y e i of the van von da di do dos das des du le les san santa al d".split())
# palabras que anuncian un título
AVISA = {llano(x) for x in """libro libros novela novelas obra obras ensayo cuento relato poema poemario saga trilogía titulado titulada llama llamado llamada leer leído leyendo leí lee lectura escribió escrito publicó
llibre llibres novel·la assaig conte poema titulat titulada diu llegir llegit llegint va escriure
book books novel essay story poem titled called read reading wrote published
livre livres roman essai nouvelle poème intitulé appelle lire lu écrit
romanzo saggio racconto poesia intitolato chiama leggere letto scritto
romance ensaio conto intitulado chama ler lido escreveu buch roman gelesen heißt""".split()}
CASOS = {"es": ("novela", "libro"), "ca": ("novel·la", "llibre"), "en": ("novel", "book"), "fr": ("roman", "livre"), "it": ("romanzo", "libro"), "pt": ("livro", "romance"), "de": ("Roman", "Buch")}
LIBRO = {"Q7725634", "Q571", "Q8261", "Q47461344", "Q277759", "Q1667921", "Q35760", "Q49084", "Q25379", "Q149537", "Q14406742", "Q1279564", "Q37484", "Q12308638", "Q104213567"}
ultima = {}


def pide(u, q=None, espera=.1, maximo=25 << 20):
    """Una petición, dejando un respiro entre una y otra a la misma web. Si están saturados, se espera y se repite."""
    if q:
        u += "?" + urllib.parse.urlencode(q)
    web = urllib.parse.urlparse(u).netloc
    for intento in range(4):
        time.sleep(max(0., ultima.get(web, 0) + espera - time.monotonic()))
        try:
            with urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": AGENTE, "Accept-Encoding": "gzip"}), timeout=25) as r:
                b = r.read(maximo + 1)
                if len(b) > maximo:
                    raise ValueError("Imagen demasiado grande.")
                return gzip.decompress(b) if r.headers.get("Content-Encoding") == "gzip" else b
        except urllib.error.HTTPError as e:
            if e.code not in (429, 500, 502, 503, 504) or intento == 3:
                raise
            time.sleep(min(30, int(e.headers.get("Retry-After") or 0) or 3 * 2 ** intento) if str(e.headers.get("Retry-After") or "0").isdigit() else 5)
        except (urllib.error.URLError, TimeoutError):
            if intento == 3:
                raise
            time.sleep(2 * 2 ** intento)
        finally:
            ultima[web] = time.monotonic()


def api(web, **q):
    return json.loads(pide(f"https://{web}/w/api.php", {"format": "json", "formatversion": 2, **q}))


def de_50(L):
    L = list(L)
    return [L[i:i + 50] for i in range(0, len(L), 50)]


# ---------- qué parece un nombre ----------
def candidatos(W):
    """[(desde, hasta, texto, dudoso, anunciado)]: grupos de hasta siete palabras que empiezan en mayúscula."""
    P = []
    for i, w in enumerate(W):
        t = APOSTROFO.sub("", re.sub(r"^[^\w]+|[^\w]+$", "", w["p"]))
        P.append({"t": t, "ini": i == 0 or W[i - 1]["p"].rstrip("\"»)")[-1:] in tuple(".?!…"), "corta": not w["p"][-1:].isalnum(), "abre": w["p"][:1] in "«\"“"})
    sueltas = {p["t"].lower() for p in P if p["t"][:1].islower()}
    dentro = {p["t"] for p in P if p["t"][:1].isupper() and not p["ini"]}
    R = []
    for i, p in enumerate(P):
        if not p["t"][:1].isupper() or len(p["t"]) < 2:
            continue
        avisado = p["abre"] or any(llano(q["t"]) in AVISA for q in P[max(0, i - 5):i])
        for k in range(1, 8):
            j = i + k
            if j > len(P) or k > 1 and P[j - 2]["corta"]:
                break
            G = [q["t"] for q in P[i:j]]
            if k > 1 and G[-1].lower() in UNE:
                continue
            nombre = all(g[:1].isupper() or g.lower() in UNE or g.isdigit() for g in G)
            if not nombre and p["ini"] and not avisado:
                break                # sería mandar fuera un trozo de frase cualquiera
            if k == 1 and (p["t"].lower() in sueltas or p["ini"] and p["t"] not in dentro and len(p["t"]) < 5):
                continue
            R.append((i, j, " ".join(G), k == 1 and p["ini"] and p["t"] not in dentro, avisado))
    return R


# ---------- qué es ----------
def paginas(titulos, idioma):
    """{título pedido: página}. Sigue las redirecciones."""
    R = {}
    for L in de_50(dict.fromkeys(titulos)):
        d = api(f"{idioma}.wikipedia.org", action="query", titles="|".join(L), redirects=1, prop="pageprops", ppprop="wikibase_item|disambiguation")["query"]
        pasa = {x["from"]: x["to"] for x in (*d.get("normalized", []), *d.get("redirects", []))}
        por = {p["title"]: p for p in d["pages"] if not p.get("missing") and not p.get("invalid")}
        for t in L:
            v, n = t, 0
            while v in pasa and n < 4:
                v, n = pasa[v], n + 1
            if v in por:
                q = por[v].get("pageprops", {})
                R[t] = {"titulo": v, "q": q.get("wikibase_item"), "varias": "disambiguation" in q}
    return R


def datos(ids, idioma):
    R = {}
    for L in de_50(dict.fromkeys(i for i in ids if i)):
        d = api("www.wikidata.org", action="wbgetentities", ids="|".join(L), props="claims|sitelinks|labels", languages=f"{idioma}|es|en|mul")
        for q, e in d.get("entities", {}).items():
            v = lambda p: [x["mainsnak"]["datavalue"]["value"] for x in e.get("claims", {}).get(p, []) if "datavalue" in x["mainsnak"] and x.get("rank") != "deprecated"]
            tipo = {x["id"] for x in v("P31")}
            que = "persona" if "Q5" in tipo else "libro" if tipo & LIBRO or v("P50") and not v("P577") == [] and not v("P57") else "obra" if v("P57") or v("P170") else "lugar" if v("P625") else None
            n = e.get("labels", {})
            R[q] = {"que": que, "foto": (v("P18") or (v("P41") if que == "lugar" else []) or [None])[0], "autor": [x["id"] for x in v("P50")][:2], "fama": len(e.get("sitelinks", {})),
                    "nombre": next((n[i]["value"] for i in (idioma, "mul", "es", "en") if i in n), "")}
    return R


def reconoce(W, idioma):
    """[{q, que, texto, ...}] por orden de aparición, sin repetir."""
    C = candidatos(W)
    formas = lambda t: [t] if " " not in t else [t, t[0] + t[1:].lower()]
    pide_ = [f for *_, t, _, _ in C for f in formas(t)]
    print("5%", flush=True)
    G = paginas(pide_, idioma)
    pagina = lambda t: next((G[f] for f in formas(t) if f in G and G[f]["q"]), None)
    # «El resplandor» puede ser muchas cosas: si se está hablando de libros, se mira si hay una novela con ese nombre
    mas = [f"{f} ({c})" for *_, t, _, avisa in C if (avisa or " " in t) and (pagina(t) or {}).get("varias") or avisa and " " in t and not pagina(t) for f in formas(t) for c in CASOS.get(idioma, ())]
    G2 = paginas(mas, idioma)
    print("20%", flush=True)
    X = []
    for i, j, t, dudoso, avisa in C:
        g = pagina(t)
        if not g and avisa or g and g["varias"]:
            g = next((G2[f"{f} ({c})"] for f in formas(t) for c in CASOS.get(idioma, ()) if f"{f} ({c})" in G2), g)
        if g and g["q"] and not g["varias"]:
            X.append((i, j, t, dudoso, g["q"]))
    E = datos([x[4] for x in X], idioma)
    print("30%", flush=True)
    usado, R, apellidos = set(), {}, {}
    for i, j, t, dudoso, q in sorted(X, key=lambda x: (x[0] - x[1], x[0])):      # manda el nombre más largo
        e = E.get(q) or {"que": None}
        k = j - i
        if not e["que"] or e["fama"] < (60 if dudoso else 15 if k == 1 else 3) or usado & set(range(i, j)):
            continue
        if k == 1 and llano(t) in apellidos:     # «Lorca», cuando ya se ha dicho «Federico García Lorca»
            continue
        usado |= set(range(i, j))
        if e["que"] == "persona" and k > 1:
            apellidos[llano(t.split()[-1])] = q
        x = R.setdefault(q, {"q": q, **e, "texto": t, "donde": i, "otros": []})
        x["donde"] = min(x["donde"], i)
        if t != x["texto"] and t not in x["otros"]:
            x["otros"].append(t)
    for a, q in apellidos.items():
        t = R[q]["texto"].split()[-1]
        if len(a) > 3 and t not in R[q]["otros"] and not any(re.sub(r"\W", "", w["p"]) == t.lower() for w in W):     # «Clear» no, si también se dice «clear»
            R[q]["otros"].append(t)
    return sorted(R.values(), key=lambda x: x["donde"])


# ---------- su imagen ----------
def texto_plano(h):
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", h or ""))).strip()


def de_commons(X):
    """{archivo: (enlace, crédito)}: la foto de cada uno, con su autor y su licencia."""
    R = {}
    for L in de_50(dict.fromkeys(x["foto"] for x in X if x["foto"])):
        d = api("commons.wikimedia.org", action="query", titles="|".join("File:" + f for f in L), prop="imageinfo", iiprop="url|extmetadata|mime", iiurlwidth=1280,
                iiextmetadatafilter="Artist|LicenseShortName|LicenseUrl")["query"]
        otra = {x["to"]: x["from"] for x in d.get("normalized", [])}
        for p in d["pages"]:
            i = (p.get("imageinfo") or [None])[0]
            if not i or not i["mime"].startswith("image/"):
                continue
            m = {k: str(v["value"]) for k, v in i.get("extmetadata", {}).items()}
            lic = texto_plano(m.get("LicenseShortName"))
            if not lic:
                continue
            autor = texto_plano(m.get("Artist"))[:90] or "autor desconocido"
            pag = urllib.parse.unquote(i["descriptionurl"]).replace(" ", "_")
            R[otra.get(p["title"], p["title"]).split(":", 1)[1].replace("_", " ")] = (i.get("thumburl") or i["url"], f"{autor}, {lic}" + (f" ({m['LicenseUrl']})" if m.get("LicenseUrl") else "") + f", {pag}")
    return R


LENGUA = {"es": "spa", "ca": "cat", "en": "eng", "fr": "fre", "it": "ita", "pt": "por", "de": "ger"}


def portada(x, autores, idioma):
    """La portada en Open Library, si es posible de una edición en el idioma en que se habla. Solo si el título y el autor coinciden."""
    # «La sombra del viento (bolsillo)» sí; «Hábitos atómicos en acción» no es «Hábitos atómicos»
    es = lambda a, b: bool(llano(b)) and llano(b) in (llano(a), llano(re.split(r"\s*[:(\[/;,]|\. | [-–—] ", a)[0]))
    enlace = lambda i: f"https://covers.openlibrary.org/b/id/{int(i)}-L.jpg?default=false"
    otra = None
    for t in dict.fromkeys([x["nombre"], x["texto"]]):
        if not t:
            continue
        d = json.loads(pide("https://openlibrary.org/search.json", {"q": 'title:"' + t.replace('"', " ") + '"', "limit": 6, "fields": "key,title,author_name,cover_i", **({"author": autores[0]} if autores else {})}, 1.1))
        L = [l for l in d.get("docs", []) if (any(llano(n).endswith(llano(autores[0].split()[-1])) for n in l.get("author_name", [])) if autores else llano(l.get("title", "")) == llano(t))]
        for l in L[:2]:
            if not re.fullmatch(r"/works/OL\d+W", l.get("key", "")):
                continue
            for e in json.loads(pide(f"https://openlibrary.org{l['key']}/editions.json", {"limit": 300}, 1.1)).get("entries", []):
                c = [i for i in e.get("covers", []) if isinstance(i, int) and i > 0]
                if c and f"/languages/{LENGUA.get(idioma)}" in [q.get("key") for q in e.get("languages", [])] and es(e.get("title", ""), t):
                    return enlace(c[0])
        otra = otra or next((l["cover_i"] for l in L if l.get("cover_i") and es(l.get("title", ""), t)), None)
    return enlace(otra) if otra else None


def baja(u, espera):
    host = urllib.parse.urlparse(u)
    if host.scheme != "https" or not re.search(r"(^|\.)(wikimedia|openlibrary)\.org$", host.netloc):
        raise ValueError("Esa imagen no viene de donde debería.")
    return pide(u, None, espera)


def busca(C):
    p = lee(C / "proyecto.json")
    idioma = p["respuestas"].get("idioma", "es")
    W = []
    for c in p["clips"]:
        W += repasa(lee(C / f"{c['id']}.json"), idioma)
    if not W:
        return
    ya = {m.get("auto") for m in p.get("imagenes", [])} | set(p.get("descartadas", []))
    X, cuenta = [], dict.fromkeys(MAXIMO, 0)
    for x in reconoce(W, idioma):
        cuenta[x["que"]] += 1
        if x["q"] not in ya and cuenta[x["que"]] <= MAXIMO[x["que"]]:
            X.append(x)
    nombres_ = datos([a for x in X if x["que"] == "libro" for a in x["autor"]], idioma)
    F = de_commons(X)
    for n, x in enumerate(X):
        try:
            u = cred = None
            if x["que"] == "libro":
                autores = [nombres_[a]["nombre"] for a in x["autor"] if nombres_.get(a, {}).get("nombre")]
                u = portada(x, autores, idioma)
                cred = "portada de Open Library (openlibrary.org). Los derechos son de su editorial" if u else None
            if not u and x["foto"]:
                u, cred = F.get(x["foto"].replace("_", " "), (None, None))
            if u:
                i = secrets.token_hex(4)
                f = C / f"_{i}.web"
                try:
                    f.write_bytes(baja(u, 1.1 if "openlibrary" in u else .1))
                    guarda(f, C, i)
                finally:
                    f.unlink(missing_ok=True)
                print("+" + json.dumps({"id": i, "nombre": x["texto"][:120], "alias": ", ".join(x["otros"])[:200], "tiempos": "", "portada": False, "auto": x["q"], "que": x["que"], "credito": f"{x['nombre'] or x['texto']}: {cred}."}, ensure_ascii=False), flush=True)
        except (OSError, ValueError, KeyError) as e:      # si una falla, se sigue con las demás
            print("Sin imagen:", repr(e)[:160], flush=True)
        print(f"{35 + 65 * (n + 1) // len(X)}%", flush=True)


if __name__ == "__main__":
    try:
        busca(Path(sys.argv[1]))
    except (urllib.error.URLError, TimeoutError) as e:
        print(repr(e))
        raise SystemExit("No he podido buscar las imágenes. Mira que haya internet.")
