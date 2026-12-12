"""Static bibliography shared by both languages and the individual publication pages."""

from html import escape
from pathlib import Path
from textwrap import indent
import json
import re


TYPES = {
    "book": ("Livro", "Book"),
    "chapter": ("Capítulo", "Book chapter"),
    "article": ("Artigo", "Article"),
    "dissertation": ("Tese de doutorado", "PhD dissertation"),
    "thesis": ("Dissertação de mestrado", "Master’s thesis"),
}

LINKS = {
    "book_pdf": ("Livro em PDF", "Book PDF"),
    "chapter": ("Capítulo", "Chapter"),
    "article_pdf": ("Artigo em PDF", "Article PDF"),
    "data": ("Dados e scripts", "Data and scripts"),
    "note": ("Nota de pesquisa", "Research note"),
    "journal": ("Revista", "Journal"),
    "open": ("Acesso aberto", "Open access"),
    "dissertation_pdf": ("Tese em PDF", "Dissertation PDF"),
    "thesis_pdf": ("Dissertação em PDF", "Thesis PDF"),
}

FILTERS = {
    "all": ("Todas", "All"),
    "article": ("Artigos", "Articles"),
    "book": ("Livros e capítulos", "Books and chapters"),
    "thesis": ("Teses e dissertações", "Theses"),
    "data": ("Com dados", "With data"),
}


def work_pages(root: Path, pages: list[dict]) -> dict[str, dict]:
    """Resolve English URLs via the existing language pairs, preserving list order."""
    works = json.loads((root / "publications.json").read_text(encoding="utf-8"))
    articles = {page["url"]: page for page in pages if page["og_type"] == "article"}
    result = {}
    for work in works:
        pt = work["url"]
        en = articles[pt]["alternate"]
        if pt in result or en in result or articles[en]["alternate"] != pt:
            raise ValueError(f"Invalid or repeated publication pair: {pt}, {en}")
        result[pt] = result[en] = work
    if missing := articles.keys() - result.keys():
        raise ValueError(f"Missing references in publications.json: {sorted(missing)}")
    return result


def resources(work: dict, en: bool) -> str:
    return "\n".join(
        f'<a href="{escape(url)}" target="_blank" rel="noopener">{LINKS[key][en]}</a>'
        for key, url in work["links"].items()
    )


def reference(work: dict, en: bool) -> str:
    label = "Copy citation" if en else "Copiar referência"
    if "doi" in work:
        doi = escape(work["doi"])
        identifier = f'<a href="https://doi.org/{doi}">https://doi.org/{doi}</a>'
    else:
        identifier = f'ISBN {escape(work["isbn"])}'
    authors = work["authors"].replace(" e ", " and ") if work["language"] == "en" else work["authors"]
    ref = f'{authors} ({work["year"]}). {work["title"]}. {work["source"]}.'
    return (
        f'<p class="reference" lang="{work["language"]}">{escape(ref)} {identifier}</p>\n'
        f'<button type="button" data-copy=".reference" hidden>{label}</button>'
    )


def byline(work: dict, en: bool) -> str:
    authors = work["authors"]
    if en:
        authors = authors.replace(" e ", " and ")
    venue = work["source"].split(". ")[0]
    if work["type"] in ("thesis", "dissertation"):
        venue = "University of São Paulo" if en else "Universidade de São Paulo"
    return f'{escape(authors)} <span aria-hidden="true">·</span> <em>{escape(venue)}</em>'


def list_entry(url: str, work: dict, lang: str) -> str:
    en = lang == "en"
    slug = work["url"].strip("/").split("/")[-1]
    kind = work["type"]
    group = {"dissertation": "thesis", "chapter": "book"}.get(kind, kind)
    if "data" in work["links"]:
        group += " data"
    summary = "Summary" if en else "Resumo"
    more = "Read full summary" if en else "Ler sumário completo"
    return f'''<article class="publication" data-group="{group}">
  <div class="meta">
    <span class="year">{work["year"]}</span>
    <span class="kind">{TYPES[kind][en]}</span>
  </div>
  <div>
    <h3><a lang="{work["language"]}" href="{escape(url)}">{escape(work["title"])}</a></h3>
    <p class="by">{byline(work, en)}</p>
    <div class="resources">
{indent(resources(work, en), "      ")}
      <button type="button" hidden aria-controls="summary-{slug}" aria-expanded="true">{summary}</button>
    </div>
    <div class="abstract" id="summary-{slug}">
      <p>{escape(work["summary"][lang])}</p>
      <a href="{escape(url)}">{more}</a>
{indent(reference(work, en), "      ")}
    </div>
  </div>
</article>'''


def publication_list(entries: list[tuple[str, dict]], lang: str) -> str:
    en = lang == "en"
    title = "Selected publications" if en else "Publicações selecionadas"
    label = "Filter publications" if en else "Filtrar publicações"
    count = "works" if en else "trabalhos"
    options = "\n".join(f'<option value="{key}">{value[en]}</option>' for key, value in FILTERS.items())
    cards = "\n".join(list_entry(url, work, lang) for url, work in entries)
    return f'''<div class="headline">
  <h2>{title}</h2>
  <select id="filter" aria-label="{label}" aria-controls="works" hidden>
{indent(options, "    ")}
  </select>
  <p class="count" role="status">{len(entries)} {count}</p>
</div>
<div id="works">
{indent(cards, "  ")}
</div>'''


def publication_intro(work: dict, en: bool) -> str:
    cite = "How to cite" if en else "Como citar"
    return f'''<p class="kicker">{TYPES[work["type"]][en]} · {work["year"]}</p>
<h1 lang="{work["language"]}">{escape(work["title"])}</h1>
<p class="by">{byline(work, en)}</p>
<div class="resources">
{indent(resources(work, en), "  ")}
</div>
<details class="citation">
  <summary>{cite}</summary>
{indent(reference(work, en), "  ")}
</details>'''


def update_publications(document: str, page: dict, pages: list[dict], works: dict[str, dict]) -> str:
    if page.get("target"):
        return document
    if page["og_type"] == "profile":
        urls = {item["url"] for item in pages if item["lang"] == page["lang"]}
        entries = [(url, work) for url, work in works.items() if url in urls]
        content = publication_list(entries, page["lang"])
    else:
        content = publication_intro(works[page["url"]], page["lang"] == "en")
    pattern = r"(?ms)^( *)<!-- bibliography -->.*?^\1<!-- /bibliography -->"
    block = f"<!-- bibliography -->\n{content}\n<!-- /bibliography -->"
    updated, n = re.subn(pattern, lambda m: indent(block, m[1]), document)
    if n != 1:
        raise ValueError(f'Missing or repeated bibliography markers in {page["file"]}')
    return updated
