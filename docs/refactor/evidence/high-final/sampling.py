"""Lectura pública limitada. Sin persistencia de cuerpos, enlaces ni personas."""
import json
import time
import re
import sys
from urllib.parse import urlsplit
from urllib.robotparser import RobotFileParser
from pathlib import Path
from xml.etree import ElementTree
from bs4 import BeautifulSoup
from dotenv import load_dotenv

here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parents[3]))
load_dotenv(dotenv_path=here/"none")
from utils.safe_http import safe_get

robots={}
agent="LVR-EditorialQA/1.0"


def get(url, kind="html"):
    parsed=urlsplit(url)
    origin="https://"+parsed.netloc
    if parsed.scheme!="https" or parsed.query:
        raise ValueError("URL")
    time.sleep(1)
    if origin not in robots:
        robot=RobotFileParser()
        response=safe_get(origin+"/robots.txt",timeout=6,headers={"User-Agent":agent})
        if response.status_code not in (200,404):
            raise ValueError("robots")
        robot.parse(response.text.splitlines() if response.ok else [])
        robots[origin]=robot
    if not robots[origin].can_fetch(agent,url):
        raise ValueError("robots")
    with safe_get(url,timeout=9,stream=True,headers={"User-Agent":agent}) as r:
        r.raise_for_status()
        if kind not in r.headers.get("Content-Type","").lower():
            raise ValueError("tipo")
        buf=bytearray()
        for chunk in r.iter_content(32768):
            buf.extend(chunk)
            if len(buf)>4000000:
                raise ValueError("límite")
        return bytes(buf)


def words(node):
    return re.findall(r"[a-záéíóúñ]{4,}",node.get_text(" ",strip=True).lower())


if __name__=="__main__":
    out={"sample":[]}
    try:
        feed=ElementTree.fromstring(get("https://crilar.conicet.gov.ar/categoria/noticias/feed/","xml").lstrip())
        items=feed.findall(".//item")
        first=items[0]
        page=BeautifulSoup(get(first.findtext("link")),"html.parser")
        out["crilar"]=dict(n=len(items),date=first.findtext("pubDate"),
            unique=len({x.findtext("link") for x in items}),paragraphs=len(page.select("article p,.entry-content p")))
    except Exception as exc:
        out["crilar"]=type(exc).__name__
    print(out,flush=True)
    xml=ElementTree.fromstring(get("https://lavozriojana.com/sitemap.xml","xml"))
    urls=[x.text for x in xml.iter() if x.tag.endswith("}loc") and "/noticias/" in x.text]
    out["inventory"]=len(urls)
    for i in [*range(1,31,3),*range(len(urls)-2,len(urls)-102,-10),*range(101,601,100)]:
        row={"index":i}
        try:
            doc=BeautifulSoup(get(urls[i]),"html.parser")
            node=BeautifulSoup("".join(str(x) for x in doc.select(".lr-article,.article-lead")),"html.parser")
            if not node.get_text(strip=True):
                raise ValueError("Sin cuerpo delimitado")
            terms=words(node)
            sources=doc.select(".sources-list a[href]")
            row.update(terms=len(terms),sources=len(sources),headings=len(node.select("h2")),
                steps=len(node.select("li")),tables=len(node.select("table")),time=bool(node.select_one("time")))
            if sources:
                source=BeautifulSoup(get(sources[0]["href"]),"html.parser")
                body=next((source.select_one(sel) for sel in [".entry-content",".post-content",".nota-cuerpo",
                    "[itemprop=articleBody]","article","main"] if source.select_one(sel)),None)
                source_terms=words(body)
                row.update(primaryTerms=len(source_terms),independentLinks=len({urlsplit(x.get("href","")).hostname
                    for x in node.select("a[href]") if x.get("href","").startswith("https://") and
                    urlsplit(x["href"]).hostname not in {"lavozriojana.com",urlsplit(sources[0]["href"]).hostname}}),
                    shared=round(len(set(terms)&set(source_terms))/max(1,len(set(terms))),3))
        except Exception as exc:
            row["incomplete"]=type(exc).__name__
        out["sample"].append(row)
        print(row,flush=True)
        (here/"bodies.json").write_text(json.dumps(out,indent=2)+"\n",encoding="utf8")
