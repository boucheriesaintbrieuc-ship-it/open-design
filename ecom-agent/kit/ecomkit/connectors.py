"""Connecteurs boutiques : WooCommerce REST v3, Shopify Admin GraphQL,
PrestaShop Webservice.

Garde-fous communs :
- dry_run=True par défaut : affiche la charge utile, n'écrit rien ;
- statut brouillon forcé sauf publish=True explicite ;
- vérification de doublon (SKU, puis EAN, puis slug) avant toute création ;
- secrets lus uniquement depuis l'environnement, jamais depuis le dépôt.

Variables d'environnement :
  WOO_URL, WOO_KEY, WOO_SECRET
  SHOPIFY_STORE (xxx.myshopify.com), SHOPIFY_TOKEN, SHOPIFY_API_VERSION (déf. 2025-10)
  PS_URL, PS_KEY
Les boutiques déjà reliées en MCP (Hover_Store, Epicerie_Saint_Brieuc_WordPress,
Shopify) peuvent être pilotées via MCP ; build_*_payload() sert alors à
produire la charge utile à transmettre à l'outil MCP.
"""
from __future__ import annotations

import os
from xml.sax.saxutils import escape

import requests


class Duplicate(Exception):
    pass


# ---------- WooCommerce ----------

def build_woo_payload(L: dict, category_ids: list[int], publish: bool = False) -> dict:
    price = L.get("price") or {}
    variants = L.get("variants") or []
    attrs = {}
    for v in variants:
        for k, val in (v.get("attributes") or {}).items():
            attrs.setdefault(k, [])
            if val not in attrs[k]:
                attrs[k].append(val)
    p = {
        "name": L["name"], "slug": L["slug"], "type": "variable" if variants else "simple",
        "status": "publish" if publish else "draft",
        "sku": L.get("sku") or "",
        "short_description": L.get("short_description", ""),
        "description": L.get("long_description_html", ""),
        "categories": [{"id": i} for i in category_ids],
        "images": [{"src": i["url"], "alt": i.get("alt", ""), "name": i.get("filename", "")} for i in L.get("images") or [] if i.get("url")],
        "tags": [{"name": t} for t in L.get("tags") or []],
        "attributes": [{"name": k, "options": v, "variation": True, "visible": True} for k, v in attrs.items()]
                      + [{"name": k, "options": [str(v)], "visible": True, "variation": False} for k, v in (L.get("specs") or {}).items()][:30],
        "meta_data": [
            {"key": "_yoast_wpseo_title", "value": L.get("seo_title", "")},
            {"key": "_yoast_wpseo_metadesc", "value": L.get("meta_description", "")},
            {"key": "_yoast_wpseo_focuskw", "value": L.get("primary_keyword", "")},
            {"key": "_ecom_sourcing_ref", "value": L.get("ledger_id", "")},
        ],
    }
    if L.get("ean"):
        p["global_unique_id"] = L["ean"]  # champ natif WooCommerce >= 9.2
    if not variants:
        p["regular_price"] = f"{price['regular_ttc']:.2f}" if price.get("regular_ttc") else ""
        if price.get("sale_ttc"):
            p["sale_price"] = f"{price['sale_ttc']:.2f}"
        st = L.get("stock") or {}
        if st.get("quantity") is not None:
            p.update({"manage_stock": True, "stock_quantity": int(st["quantity"])})
        elif "in_stock" in st:
            p["stock_status"] = "instock" if st["in_stock"] else "outofstock"
    sh = L.get("shipping") or {}
    if sh.get("weight_kg"):
        p["weight"] = str(sh["weight_kg"])
    if sh.get("dims_cm"):
        l, w, h = sh["dims_cm"]
        p["dimensions"] = {"length": str(l), "width": str(w), "height": str(h)}
    return p


def build_woo_variations(L: dict) -> list[dict]:
    out = []
    for v in L.get("variants") or []:
        d = {"sku": v.get("sku", ""), "regular_price": f"{v['price_ttc']:.2f}" if v.get("price_ttc") else "",
             "attributes": [{"name": k, "option": val} for k, val in (v.get("attributes") or {}).items()]}
        if v.get("ean"):
            d["global_unique_id"] = v["ean"]
        if v.get("stock") is not None:
            d.update({"manage_stock": True, "stock_quantity": int(v["stock"])})
        out.append(d)
    return out


class Woo:
    def __init__(self, url=None, key=None, secret=None):
        self.url = (url or os.environ.get("WOO_URL", "")).rstrip("/")
        self.auth = (key or os.environ.get("WOO_KEY", ""), secret or os.environ.get("WOO_SECRET", ""))
        if not (self.url and all(self.auth)):
            raise RuntimeError("WOO_URL / WOO_KEY / WOO_SECRET manquants (clé REST en lecture/écriture limitée aux produits)")

    def _r(self, method, path, **kw):
        r = requests.request(method, f"{self.url}/wp-json/wc/v3/{path}", auth=self.auth, timeout=60, **kw)
        r.raise_for_status()
        return r.json()

    def find_duplicate(self, L: dict):
        for params in ({"sku": L.get("sku")}, {"search": L.get("ean")}, {"slug": L.get("slug")}):
            v = next(iter(params.values()))
            if v:
                res = self._r("GET", "products", params={**params, "status": "any", "per_page": 5})
                if res:
                    return res[0]
        return None

    def create(self, L: dict, category_ids: list[int], publish=False, dry_run=True) -> dict:
        payload = build_woo_payload(L, category_ids, publish)
        variations = build_woo_variations(L)
        if dry_run:
            return {"dry_run": True, "product": payload, "variations": variations}
        dup = self.find_duplicate(L)
        if dup:
            raise Duplicate(f"existe déjà : id={dup['id']} sku={dup.get('sku')} {dup.get('permalink')}")
        prod = self._r("POST", "products", json=payload)
        if variations:
            self._r("POST", f"products/{prod['id']}/variations/batch", json={"create": variations})
        return {"id": prod["id"], "status": prod["status"], "permalink": prod.get("permalink")}

    def batch(self, create=None, update=None, dry_run=True):
        body = {"create": create or [], "update": update or []}
        if dry_run:
            return {"dry_run": True, **{k: len(v) for k, v in body.items()}}
        out = []
        for i in range(0, max(len(body["create"]), len(body["update"])), 100):  # limite API = 100
            out.append(self._r("POST", "products/batch", json={k: v[i:i + 100] for k, v in body.items()}))
        return out


# ---------- Shopify ----------

PRODUCT_SET = """mutation productSet($input: ProductSetInput!, $synchronous: Boolean!) {
  productSet(synchronous: $synchronous, input: $input) {
    product { id handle status }
    userErrors { field message code }
  }
}"""


def build_shopify_input(L: dict, publish=False) -> dict:
    variants = L.get("variants") or []
    price = L.get("price") or {}
    opts = {}
    for v in variants:
        for k, val in (v.get("attributes") or {}).items():
            opts.setdefault(k, [])
            if val not in opts[k]:
                opts[k].append(val)
    inp = {
        "title": L["name"], "handle": L["slug"], "descriptionHtml": L.get("long_description_html", ""),
        "vendor": L.get("brand") or "", "productType": (L.get("category_path") or [""])[-1],
        "status": "ACTIVE" if publish else "DRAFT", "tags": L.get("tags") or [],
        "seo": {"title": L.get("seo_title", ""), "description": L.get("meta_description", "")},
        "files": [{"originalSource": i["url"], "alt": i.get("alt", ""), "contentType": "IMAGE"} for i in L.get("images") or [] if i.get("url")],
        "metafields": [{"namespace": "custom", "key": "specs", "type": "json", "value": __import__("json").dumps(L.get("specs") or {}, ensure_ascii=False)}],
    }
    if variants:
        inp["productOptions"] = [{"name": k, "values": [{"name": x} for x in v]} for k, v in opts.items()]
        inp["variants"] = [{"sku": v.get("sku"), "barcode": v.get("ean"), "price": v.get("price_ttc"),
                            "optionValues": [{"optionName": k, "name": val} for k, val in (v.get("attributes") or {}).items()]}
                           for v in variants]
    else:
        inp["productOptions"] = [{"name": "Title", "values": [{"name": "Default Title"}]}]
        inp["variants"] = [{"sku": L.get("sku"), "barcode": L.get("ean"), "price": price.get("sale_ttc") or price.get("regular_ttc"),
                            "compareAtPrice": price.get("regular_ttc") if price.get("sale_ttc") else None,
                            "optionValues": [{"optionName": "Title", "name": "Default Title"}]}]
    return inp


class Shopify:
    def __init__(self, store=None, token=None, version=None):
        self.store = store or os.environ.get("SHOPIFY_STORE", "")
        self.token = token or os.environ.get("SHOPIFY_TOKEN", "")
        self.version = version or os.environ.get("SHOPIFY_API_VERSION", "2025-10")
        if not (self.store and self.token):
            raise RuntimeError("SHOPIFY_STORE / SHOPIFY_TOKEN manquants (app personnalisée, scopes write_products,read_products)")

    def gql(self, q, variables=None):
        r = requests.post(f"https://{self.store}/admin/api/{self.version}/graphql.json",
                          headers={"X-Shopify-Access-Token": self.token}, json={"query": q, "variables": variables or {}}, timeout=60)
        r.raise_for_status()
        j = r.json()
        if j.get("errors"):
            raise RuntimeError(j["errors"])
        return j["data"]

    def find_duplicate(self, L):
        for q in (f"sku:{L.get('sku')}" if L.get("sku") else None, f"barcode:{L.get('ean')}" if L.get("ean") else None, f"handle:{L.get('slug')}"):
            if q:
                d = self.gql("query($q:String!){products(first:1,query:$q){nodes{id handle status}}}", {"q": q})
                if d["products"]["nodes"]:
                    return d["products"]["nodes"][0]
        return None

    def create(self, L, publish=False, dry_run=True):
        inp = build_shopify_input(L, publish)
        if dry_run:
            return {"dry_run": True, "input": inp}
        dup = self.find_duplicate(L)
        if dup:
            raise Duplicate(f"existe déjà : {dup}")
        d = self.gql(PRODUCT_SET, {"input": inp, "synchronous": True})["productSet"]
        if d["userErrors"]:
            raise RuntimeError(d["userErrors"])
        return d["product"]


# ---------- PrestaShop ----------

def build_prestashop_xml(L: dict, category_ids: list[int], lang_id: int = 1, publish=False) -> str:
    price = L.get("price") or {}
    tva = L.get("tva", 0.20)
    ht = (price.get("regular_ttc") or 0) / (1 + tva)

    def lang(v):
        return f'<language id="{lang_id}"><![CDATA[{v or ""}]]></language>'
    cats = "".join(f"<category><id>{c}</id></category>" for c in category_ids)
    return f"""<?xml version="1.0" encoding="UTF-8"?>
<prestashop xmlns:xlink="http://www.w3.org/1999/xlink"><product>
<id_category_default>{category_ids[0] if category_ids else 2}</id_category_default>
<reference>{escape(L.get('sku') or '')}</reference><ean13>{L.get('ean') or ''}</ean13>
<price>{ht:.6f}</price><active>{1 if publish else 0}</active><state>1</state>
<available_for_order>1</available_for_order><show_price>1</show_price>
<name>{lang(L['name'])}</name><link_rewrite>{lang(L['slug'])}</link_rewrite>
<description>{lang(L.get('long_description_html'))}</description>
<description_short>{lang(L.get('short_description'))}</description_short>
<meta_title>{lang(L.get('seo_title'))}</meta_title><meta_description>{lang(L.get('meta_description'))}</meta_description>
<associations><categories>{cats}</categories></associations>
</product></prestashop>"""


class PrestaShop:
    def __init__(self, url=None, key=None):
        self.url = (url or os.environ.get("PS_URL", "")).rstrip("/")
        self.key = key or os.environ.get("PS_KEY", "")
        if not (self.url and self.key):
            raise RuntimeError("PS_URL / PS_KEY manquants (clé webservice : products, images, categories, combinations uniquement)")

    def find_duplicate(self, L):
        if L.get("sku"):
            r = requests.get(f"{self.url}/api/products", params={"filter[reference]": f"[{L['sku']}]", "output_format": "JSON"}, auth=(self.key, ""), timeout=60)
            r.raise_for_status()
            j = r.json() if r.text.strip() not in ("", "[]") else {}
            if j.get("products"):
                return j["products"][0]
        return None

    def create(self, L, category_ids, publish=False, dry_run=True):
        xml = build_prestashop_xml(L, category_ids, publish=publish)
        if dry_run:
            return {"dry_run": True, "xml": xml}
        dup = self.find_duplicate(L)
        if dup:
            raise Duplicate(f"existe déjà : {dup}")
        r = requests.post(f"{self.url}/api/products", data=xml.encode(), auth=(self.key, ""), headers={"Content-Type": "application/xml"}, timeout=60)
        r.raise_for_status()
        return {"response": r.text[:500]}
