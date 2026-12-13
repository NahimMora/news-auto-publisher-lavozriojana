"""Muestra sistemática web optativa. Solo HTML público, sin JS ni cuentas."""
import json
import sys
import time
import unicodedata
import xml.etree.ElementTree as ET
from urllib.parse import urlsplit
from pathlib import Path

from bs4 import BeautifulSoup

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from utils.safe_http import safe_get


def fold(text):
    return " ".join(unicodedata.normalize("NFC", text).casefold().split())


def measure(url):
    row = {}
    with safe_get(url, timeout=10) as response:
        row["http"] = response.status_code
        if response.status_code != 200:
            return row
        html = BeautifulSoup(response.content, "html.parser")
    source = html.select(".sources-box a[href]")
    prose = " ".join(p.get_text(" ", strip=True) for p in html.select(".article-main .lr-article, .article-main .article-lead"))
    row.update(canonical=bool(html.select_one('link[rel=canonical]') and
                              html.select_one('link[rel=canonical]').get("href") == url),
               h1=len(html.select("h1")), sources=len(source), words=len(prose.split()),
               missingAlt=len(html.select("img:not([alt])")), schema=False, headline=None)
    for script in html.select('script[type="application/ld+json"]'):
        value = json.loads(script.string or "{}")
        if isinstance(value, dict) and value.get("@type") == "NewsArticle":
            row["schema"] = True
            row["headline"] = bool(html.h1 and value.get("headline") == html.h1.get_text(strip=True))
            row["sameFolded"] = bool(html.h1 and fold(value.get("headline", "")) == fold(html.h1.get_text(strip=True)))
    row["officialLink"] = any((urlsplit(a["href"]).hostname or "").endswith((".gob.ar", ".gov.ar", ".edu.ar"))
                              for a in source)
    if row["officialLink"] and len(source) == 1:
        link = source[0]["href"]
        parts = urlsplit(link)
        if parts.scheme == "https" and not (parts.query or parts.username or parts.password):
            time.sleep(1)
            try:
                with safe_get(link, timeout=9, stream=True) as primary:
                    row["primaryHttp"] = primary.status_code
                    if primary.status_code == 200 and "text/html" in primary.headers.get("Content-Type",""):
                        src = BeautifulSoup(next(primary.iter_content(750000), b""), "html.parser")
                        paras = " ".join(p.get_text(" ", strip=True) for p in src.select("article p, main p, .entry-content p"))
                        if paras:
                            row["sourceWords"] = len(paras.split())
                            def phrases(text):
                                words = fold(text).split()
                                return {tuple(words[n:n+8]) for n in range(len(words)-7)}
                            sequences = phrases(prose)
                            row["shared8"] = len(sequences & phrases(paras))
                            row["unique8"] = len(sequences)
            except Exception as exc:
                row["primaryError"] = type(exc).__name__
    return row


if __name__ == "__main__":
    with safe_get("https://lavozriojana.com/sitemap.xml", timeout=10) as page:
        page.raise_for_status()
        urls = [n.text for n in ET.fromstring(page.content).iter() if n.tag.endswith("loc") and
                (n.text or "").startswith("https://lavozriojana.com/noticias/")]
    rows = []
    for i in range(20):
        index = (2*i+1)*len(urls)//40
        time.sleep(1)
        try:
            rows.append(dict(index=index, **measure(urls[index])))
        except Exception as exc:
            rows.append(dict(index=index, error=type(exc).__name__))
    print(json.dumps({"items":len(urls),"sample":rows}, indent=2))
