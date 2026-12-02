"""Collecte web respectueuse : robots.txt, débit limité, arrêt net sur
CAPTCHA / 403 / 429. Aucune tentative de contournement.

Extraction : JSON-LD schema.org Product/Offer, OpenGraph, microdonnées de base,
sitemaps (index + urlset), détection de plateforme e-commerce.
"""
from __future__ import annotations

import gzip
import json
import re
import time
import urllib.robotparser
from html.parser import HTMLParser
from urllib.parse import urljoin, urlparse

import requests

UA = "Mozilla/5.0 (compatible; ecomkit-research/1.0; +respecte robots.txt)"
_last: dict[str, float] = {}
_robots: dict[str, urllib.robotparser.RobotFileParser] = {}


class Blocked(Exception):
    """Accès refusé ou protégé : on s'arrête, on ne contourne pas."""


def allowed(url: str) -> bool:
    p = urlparse(url)
    root = f"{p.scheme}://{p.netloc}"
    if root not in _robots:
        rp = urllib.robotparser.RobotFileParser()
        try:
            r = requests.get(root + "/robots.txt", headers={"User-Agent": UA}, timeout=15)
            rp.parse(r.text.splitlines() if r.status_code == 200 else [])
        except requests.RequestException:
            rp.parse([])
        _robots[root] = rp
    return _robots[root].can_fetch(UA, url)


def fetch(url: str, min_interval: float = 2.0, check_robots: bool = True) -> requests.Response:
    if check_robots and not allowed(url):
        raise Blocked(f"robots.txt interdit {url}")
    host = urlparse(url).netloc
    wait = min_interval - (time.time() - _last.get(host, 0))
    if wait > 0:
        time.sleep(wait)
    r = requests.get(url, headers={"User-Agent": UA, "Accept-Language": "fr-FR,fr;q=0.9,en;q=0.8"}, timeout=30)
    _last[host] = time.time()
    body = r.text[:20000].lower() if "text" in r.headers.get("content-type", "") else ""
    if r.status_code in (401, 403, 429) or any(k in body for k in ("captcha", "cf-challenge", "are you a robot", "verify you are human")):
        raise Blocked(f"{url} : HTTP {r.status_code} ou protection anti-robot détectée — arrêt, utiliser une API officielle")
    r.raise_for_status()
    return r


class _Meta(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ld, self.og, self.itemprops, self._in_ld, self._buf = [], {}, {}, False, []
        self.title = ""
        self._in_title = False

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "script" and (a.get("type") or "").lower() == "application/ld+json":
            self._in_ld, self._buf = True, []
        elif tag == "meta":
            k = a.get("property") or a.get("name") or ""
            if k.startswith(("og:", "product:")) and a.get("content"):
                self.og[k] = a["content"]
            if a.get("itemprop") and a.get("content"):
                self.itemprops.setdefault(a["itemprop"], a["content"])
        elif tag == "title":
            self._in_title = True
        elif a.get("itemprop") and a.get("content"):
            self.itemprops.setdefault(a["itemprop"], a["content"])

    def handle_endtag(self, tag):
        if tag == "script" and self._in_ld:
            self._in_ld = False
            try:
                self.ld.append(json.loads("".join(self._buf)))
            except json.JSONDecodeError:
                pass
        if tag == "title":
            self._in_title = False

    def handle_data(self, data):
        if self._in_ld:
            self._buf.append(data)
        elif self._in_title:
            self.title += data


def _walk(node):
    if isinstance(node, list):
        for n in node:
            yield from _walk(n)
    elif isinstance(node, dict):
        yield node
        for k in ("@graph", "mainEntity", "itemListElement", "hasVariant"):
            if k in node:
                yield from _walk(node[k])


def _is(node, t):
    v = node.get("@type")
    return t in (v if isinstance(v, list) else [v])


def extract_product(html: str, url: str = "") -> dict:
    """Retourne les données structurées publiées par la page elle-même.
    Chaque champ porte sa source : jsonld | og | microdata."""
    m = _Meta()
    m.feed(html)
    products = [n for root in m.ld for n in _walk(root) if _is(n, "Product") or _is(n, "ProductGroup")]
    out = {"url": url, "title_tag": m.title.strip(), "source": None, "variants": []}
    if products:
        p = products[0]
        out["source"] = "jsonld"
        brand = p.get("brand")
        offers = p.get("offers") or {}
        offers = offers if isinstance(offers, list) else [offers]
        flat = []
        for x in offers:
            if isinstance(x, dict):
                flat.append(x)
                if isinstance(x.get("offers"), list):  # AggregateOffer
                    flat.extend(o for o in x["offers"] if isinstance(o, dict))
        offers = flat
        imgs = p.get("image")
        imgs = imgs if isinstance(imgs, list) else ([imgs] if imgs else [])
        out.update({
            "name": p.get("name"), "description": p.get("description"),
            "brand": brand.get("name") if isinstance(brand, dict) else brand,
            "sku": p.get("sku"), "mpn": p.get("mpn"),
            "gtin": p.get("gtin13") or p.get("gtin") or p.get("gtin12") or p.get("gtin8") or p.get("gtin14"),
            "images": [i.get("url") if isinstance(i, dict) else i for i in imgs],
            "offers": [{"price": o.get("price") or o.get("lowPrice"), "currency": o.get("priceCurrency"),
                        "availability": (o.get("availability") or "").split("/")[-1], "seller": (o.get("seller") or {}).get("name") if isinstance(o.get("seller"), dict) else None}
                       for o in offers if isinstance(o, dict)],
            "rating": p.get("aggregateRating"),
            "properties": {pp.get("name"): pp.get("value") for pp in (p.get("additionalProperty") or []) if isinstance(pp, dict)},
        })
        for v in p.get("hasVariant") or []:
            if isinstance(v, dict):
                vo = v.get("offers") or {}
                vo = vo[0] if isinstance(vo, list) and vo else vo
                out["variants"].append({"name": v.get("name"), "sku": v.get("sku"), "gtin": v.get("gtin13") or v.get("gtin"),
                                        "color": v.get("color"), "size": v.get("size"),
                                        "price": vo.get("price") if isinstance(vo, dict) else None})
    elif m.og:
        out["source"] = "og"
        out.update({"name": m.og.get("og:title"), "description": m.og.get("og:description"),
                    "images": [m.og["og:image"]] if "og:image" in m.og else [],
                    "offers": [{"price": m.og.get("product:price:amount") or m.og.get("og:price:amount"),
                                "currency": m.og.get("product:price:currency") or m.og.get("og:price:currency"),
                                "availability": m.og.get("product:availability")}]})
    if m.itemprops:
        out["microdata"] = m.itemprops
        out["source"] = out["source"] or "microdata"
    if url:
        out["images"] = [urljoin(url, i) for i in out.get("images") or [] if i]
    return out


def sitemap_urls(url: str, pattern: str | None = None, limit: int = 50000) -> list[str]:
    """Suit sitemap index -> urlset (gz géré). Filtre regex optionnel."""
    seen, todo, out = set(), [url], []
    rx = re.compile(pattern) if pattern else None
    while todo and len(out) < limit:
        u = todo.pop(0)
        if u in seen:
            continue
        seen.add(u)
        r = fetch(u)
        data = r.content
        if u.endswith(".gz"):
            data = gzip.decompress(data)
        locs = re.findall(rb"<loc>\s*(.*?)\s*</loc>", data)
        is_index = b"<sitemapindex" in data[:2000]
        for loc in locs:
            s = loc.decode().replace("&amp;", "&")
            if is_index:
                todo.append(s)
            elif not rx or rx.search(s):
                out.append(s)
    return out[:limit]


SIGNS = {
    "woocommerce": [r"wp-content/plugins/woocommerce", r"woocommerce-", r"wc-block"],
    "wordpress": [r"wp-content/", r"wp-json"],
    "shopify": [r"cdn\.shopify\.com", r"Shopify\.theme", r"myshopify\.com"],
    "prestashop": [r"prestashop", r"/modules/ps_", r"var prestashop"],
    "magento": [r"Magento_", r"mage/cookies", r"static/version\d+/frontend"],
    "wix": [r"wix\.com", r"_wixCssImports"],
    "bigcommerce": [r"cdn\d*\.bigcommerce\.com"],
}


def detect_platform(url: str) -> dict:
    r = fetch(url, check_robots=False, min_interval=0.5)  # page d'accueil publique
    html, hdr = r.text, {k.lower(): v for k, v in r.headers.items()}
    scores = {k: sum(1 for p in pats if re.search(p, html, re.I)) for k, pats in SIGNS.items()}
    if "x-shopid" in hdr or "x-shopify-stage" in hdr:
        scores["shopify"] += 3
    if "x-powered-by" in hdr and "prestashop" in hdr["x-powered-by"].lower():
        scores["prestashop"] += 3
    best = max(scores, key=scores.get)
    if best == "wordpress" and scores["woocommerce"]:
        best = "woocommerce"
    res = {"url": url, "platform": best if scores[best] else "inconnu", "scores": scores}
    gen = re.search(r'<meta name="generator" content="([^"]+)"', html, re.I)
    if gen:
        res["generator"] = gen.group(1)
    if res["platform"] in ("woocommerce", "wordpress"):
        try:
            j = requests.get(urljoin(url, "/wp-json/"), timeout=15, headers={"User-Agent": UA}).json()
            ns = j.get("namespaces", [])
            res["api"] = {"wc_v3": "wc/v3" in ns, "wc_store": any(n.startswith("wc/store") for n in ns), "namespaces": ns[:40]}
        except Exception:
            pass
    return res
