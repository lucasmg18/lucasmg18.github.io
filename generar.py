"""Construye las seis páginas de la web, en español y en inglés, con las fichas JSON de contenido."""
import json
from html import escape
from itertools import groupby
from pathlib import Path

ROOT = Path(__file__).resolve().parent
PAGES = ["index", "investigacion", "docencia", "trayectoria", "reconocimientos", "proyectos"]
# Textos de la interfaz. Las fichas se traducen en contenido/en.json.
TEXTOS = {
    "es": {
        "archivos": {page: f"{page}.html" for page in PAGES},
        "titulos": {"index": "Inicio", "investigacion": "Investigación", "docencia": "Docencia",
                    "trayectoria": "Trayectoria", "reconocimientos": "Reconocimientos", "proyectos": "Proyectos"},
        "descripciones": {
            "index": "Lucas Martín García, investigador predoctoral en inteligencia artificial y optimización en el grupo GRAFO de la Universidad Rey Juan Carlos.",
            "investigacion": "Publicaciones y ponencias de Lucas Martín García sobre aprendizaje automático y optimización combinatoria.",
            "docencia": "Docencia universitaria y programación competitiva de Lucas Martín García.",
            "trayectoria": "Formación, experiencia, investigación y premios de Lucas Martín García.",
            "reconocimientos": "Becas, distinciones y concursos de Lucas Martín García.",
            "proyectos": "Proyectos de código abierto y aplicaciones de Lucas Martín García.",
        },
        "intros": {
            "investigacion": "Trabajo en optimización combinatoria: problemas con tantas soluciones posibles que no se pueden probar todas. Estudio cómo el aprendizaje automático puede guiar la búsqueda hacia las buenas.",
            "docencia": "Compagino la docencia en la Universidad Rey Juan Carlos con la formación de equipos de programación competitiva.",
            "trayectoria": "Lo más reciente aparece arriba. Filtra por tipo y pulsa cualquier entrada para ver los detalles.",
            "reconocimientos": "Becas, distinciones académicas y premios en concursos.",
            "proyectos": "Código abierto y aplicaciones que puedes usar o consultar.",
        },
        "filtros": [("todo", "Todo"), ("formacion", "Formación"), ("experiencia", "Experiencia"),
                    ("investigacion", "Investigación"), ("premios", "Premios y becas")],
        "plantilla": {"saltar": "Saltar al contenido", "menu_boton": "Menú", "tema": "Cambiar entre tema claro y oscuro",
                      "contacto": "¿Hablamos? Escríbeme a", "navegacion": "Principal"},
        "ahora": "Ahora", "citar": "Citar", "copiar": "Copiar BibTeX", "abrir": "Abrir todo", "filtrar": "Filtrar el cronograma",
        "cronograma": "Cronograma", "ultimas": "Últimas publicaciones", "reciente": "Trayectoria reciente",
        "mas_investigacion": "Toda la investigación", "mas_trayectoria": "Toda la trayectoria", "mas_proyectos": "Todos los proyectos",
        "otros": "Además", "publicaciones": "Publicaciones", "charlas": "Congresos y ponencias", "universidad": "Universidad",
        "competitiva": "Programación competitiva", "becas": "Becas y ayudas", "concursos": "Concursos", "distinciones": "Distinciones académicas",
    },
    "en": {
        "archivos": {"index": "index.html", "investigacion": "research.html", "docencia": "teaching.html",
                     "trayectoria": "career.html", "reconocimientos": "awards.html", "proyectos": "projects.html"},
        "titulos": {"index": "Home", "investigacion": "Research", "docencia": "Teaching",
                    "trayectoria": "Career", "reconocimientos": "Awards", "proyectos": "Projects"},
        "descripciones": {
            "index": "Lucas Martín García, predoctoral researcher in artificial intelligence and optimization in the GRAFO group at Universidad Rey Juan Carlos.",
            "investigacion": "Publications and talks by Lucas Martín García on machine learning and combinatorial optimization.",
            "docencia": "University teaching and competitive programming by Lucas Martín García.",
            "trayectoria": "Education, experience, research and awards of Lucas Martín García.",
            "reconocimientos": "Grants, honours and contests of Lucas Martín García.",
            "proyectos": "Open source projects and apps by Lucas Martín García.",
        },
        "intros": {
            "investigacion": "I work on combinatorial optimization: problems with so many possible solutions that you cannot try them all. I study how machine learning can guide the search towards the good ones.",
            "docencia": "I combine teaching at Universidad Rey Juan Carlos with training competitive programming teams.",
            "trayectoria": "The most recent entries come first. Filter by type and select any entry to see the details.",
            "reconocimientos": "Grants, academic honours and contest prizes.",
            "proyectos": "Open source code and apps you can use or explore.",
        },
        "filtros": [("todo", "All"), ("formacion", "Education"), ("experiencia", "Experience"),
                    ("investigacion", "Research"), ("premios", "Awards and grants")],
        "plantilla": {"saltar": "Skip to content", "menu_boton": "Menu", "tema": "Switch between light and dark theme",
                      "contacto": "Want to talk? Write to me at", "navegacion": "Main"},
        "ahora": "Now", "citar": "Cite", "copiar": "Copy BibTeX", "abrir": "Open all", "filtrar": "Filter the timeline",
        "cronograma": "Timeline", "ultimas": "Latest publications", "reciente": "Recent career",
        "mas_investigacion": "All research", "mas_trayectoria": "Full career", "mas_proyectos": "All projects",
        "otros": "Also", "publicaciones": "Publications", "charlas": "Conferences and talks", "universidad": "University",
        "competitiva": "Competitive programming", "becas": "Grants and scholarships", "concursos": "Contests", "distinciones": "Academic honours",
    },
}
IDIOMA = "es"
SITIO = "https://lucasmg18.github.io/"
INGLES = json.loads((ROOT / "contenido" / "en.json").read_text(encoding="utf-8-sig"))


def t(key):
    return TEXTOS[IDIOMA][key]


# Carpeta de contenido -> tipo en el cronograma
TIPOS = {
    "formacion": "formacion", "empleo": "experiencia", "publicaciones": "investigacion", "charlas": "investigacion",
    "meritos": "premios", "distinciones": "premios", "concursos": "premios",
}


def translate(item, key):
    """Aplica la traducción al inglés de una ficha."""
    if key not in INGLES:
        raise ValueError(f"Falta la traducción de {key} en contenido/en.json")
    english = dict(INGLES[key])
    labels = english.pop("enlaces", [])
    if len(labels) != len(item.get("enlaces", {})):
        raise ValueError(f"Los enlaces de {key} no coinciden con contenido/en.json")
    item.update(english)
    item["enlaces"] = dict(zip(labels, item.get("enlaces", {}).values()))
    return item


def entries(*groups):
    """Fichas de una o varias carpetas, de la más reciente a la más antigua."""
    items = []
    for group in groups:
        for path in (ROOT / "contenido" / group).glob("*.json"):
            item = json.loads(path.read_text(encoding="utf-8-sig"))
            if IDIOMA == "en":
                translate(item, f"{group}/{path.stem}")
            item["tipo"] = TIPOS.get(group, "")
            items.append(item)
    # "actual" ordena por delante de cualquier fecha AAAA-MM; el título desempata.
    return sorted(sorted(items, key=lambda i: i["titulo"]), key=lambda i: i["fecha"], reverse=True)


def links(item):
    result = []
    for label, url in item.get("enlaces", {}).items():
        if not url.startswith("https://"):
            raise ValueError(f"Enlace incorrecto en {item['titulo']}")
        result.append(f'<a href="{escape(url)}">{escape(label)}</a>')
    return f'<p class="enlaces">{"".join(result)}</p>' if result else ""


def body(item):
    text = f'<p>{escape(item["texto"])}</p>' if item.get("texto") else ""
    if item.get("descripcion"):
        text = f'<p class="autores">{escape(item["texto"])}</p><p>{escape(item["descripcion"])}</p>'
    cite = ""
    if item.get("bibtex"):
        cite = (f'<details class="cita"><summary>{t("citar")}</summary><pre tabindex="0">{escape(item["bibtex"])}</pre>'
                f'<button type="button" class="copiar" hidden>{t("copiar")}</button></details>')
    return text + links(item) + cite


def card(item, level=3):
    detail = f'<p class="detalle">{escape(item["detalle"])}</p>' if item["detalle"] else ""
    return f'<article class="ficha"><h{level}>{escape(item["titulo"])}</h{level}>{detail}{body(item)}</article>'


def timeline(items, collapsed=False):
    """Cronograma por años, siempre con lo más reciente arriba."""
    result = ""
    for year, group in groupby(items, key=lambda i: i["fecha"][:4] if i["fecha"] != "actual" else t("ahora")):
        rows = ""
        for item in group:
            head = f'<span class="titulo">{escape(item["titulo"])}</span><span class="detalle">{escape(item["detalle"])}</span>'
            if collapsed:
                inner = f'<details><summary>{head}</summary><div class="cuerpo">{body(item)}</div></details>'
            else:
                inner = card(item)
            rows += f'<li class="hito" data-tipo="{item["tipo"]}">{inner}</li>'
        result += f'<section class="anio"><h3 class="anio-num">{year}</h3><ol>{rows}</ol></section>'
    return f'<div class="cronograma">{result}</div>'


def block(anchor, title, content, extra=""):
    return f'<section class="bloque" id="{anchor}"><h2>{title}</h2>{extra}{content}</section>'


def more(page, label):
    return f'<p class="mas"><a href="{t("archivos")[page]}">{label}</a></p>'


def career():
    return [i for i in entries(*TIPOS) if i.get("cronograma", True)]


def home():
    result = (ROOT / ("portada.html" if IDIOMA == "es" else "portada.en.html")).read_text(encoding="utf-8")
    result += block("publicaciones", t("ultimas"),
                    '<div class="pareja">' + "".join(map(card, entries("publicaciones")[:2])) + "</div>" + more("investigacion", t("mas_investigacion")))
    recent = entries("formacion", "empleo")[:6]
    result += block("reciente", t("reciente"), timeline(recent, True) + more("trayectoria", t("mas_trayectoria")))
    result += block("destacados", t("titulos")["proyectos"], '<div class="pareja">' + "".join(map(card, entries("proyectos", "apps")[:2])) + "</div>" + more("proyectos", t("mas_proyectos")))
    return result


def career_page():
    items = career()
    buttons = ""
    for key, label in t("filtros"):
        count = len(items) if key == "todo" else sum(i["tipo"] == key for i in items)
        buttons += f'<button type="button" data-filtro="{key}" aria-pressed="{str(key == "todo").lower()}">{label} <span>{count}</span></button>'
    controls = (f'<div class="filtros" hidden><div role="group" aria-label="{t("filtrar")}">{buttons}</div>'
                f'<button type="button" class="desplegar" aria-pressed="false">{t("abrir")}</button></div>')
    return (f'<section class="bloque" id="cronograma"><h2 class="oculto">{t("cronograma")}</h2>{controls}{timeline(items, True)}</section>'
            + block("otros", t("otros"), '<div class="trio">' + "".join(map(card, entries("otros"))) + "</div>"))


def content(page):
    if page == "index":
        return home()
    head = f'<div class="cabecera"><h1>{t("titulos")[page]}</h1><p>{t("intros")[page]}</p></div>'
    if page == "investigacion":
        return (head + block("publicaciones", t("publicaciones"), timeline(entries("publicaciones")))
                + block("charlas", t("charlas"), timeline(entries("charlas"))))
    if page == "docencia":
        return (head + block("universidad", t("universidad"), '<div class="pareja">' + "".join(map(card, entries("asignaturas", "tfg"))) + "</div>")
                + block("entrenamiento", t("competitiva"), '<div class="trio">' + "".join(map(card, entries("entrenamiento"))) + "</div>"))
    if page == "trayectoria":
        return head + career_page()
    if page == "reconocimientos":
        return (head + block("meritos", t("becas"), timeline(entries("meritos")))
                + block("concursos", t("concursos"), timeline(entries("concursos")))
                + block("distinciones", t("distinciones"), timeline(entries("distinciones"))))
    return head + '<div class="proyectos">' + "".join(card(i, 2) for i in entries("proyectos", "apps")) + "</div>"


def address(language, page):
    """Dirección de una página respecto a la raíz de la web."""
    file = "" if page == "index" else TEXTOS[language]["archivos"][page]
    return ("en/" if language == "en" else "") + file


def generate():
    global IDIOMA
    template = (ROOT / "plantilla.html").read_text(encoding="utf-8")
    (ROOT / "en").mkdir(exist_ok=True)
    for IDIOMA in TEXTOS:
        folder, prefix = (ROOT, "") if IDIOMA == "es" else (ROOT / "en", "../")
        for page in PAGES:
            title = t("titulos")[page]
            menu = ""
            for slug in PAGES:
                current = ' aria-current="page"' if slug == page else ""
                menu += f'<a href="{t("archivos")[slug]}"{current}>{t("titulos")[slug]}</a>'
            if IDIOMA == "es":
                switch = f'<a class="idioma" href="en/{TEXTOS["en"]["archivos"][page]}" lang="en" hreflang="en" aria-label="English" title="English">EN</a>'
            else:
                switch = f'<a class="idioma" href="../{TEXTOS["es"]["archivos"][page]}" lang="es" hreflang="es" aria-label="Español" title="Español">ES</a>'
            values = {
                **t("plantilla"), "idioma": IDIOMA, "raiz": prefix, "menu": menu, "cambiar_idioma": switch,
                "titulo": "Lucas Martín García" if page == "index" else f"{title} · Lucas Martín García",
                "descripcion": escape(t("descripciones")[page]), "url": SITIO + address(IDIOMA, page),
                "url_es": SITIO + address("es", page), "url_en": SITIO + address("en", page), "contenido": content(page),
            }
            html = template
            for key, value in values.items():
                html = html.replace("{{" + key + "}}", value)
            (folder / t("archivos")[page]).write_text(html, encoding="utf-8")


if __name__ == "__main__":
    generate()
