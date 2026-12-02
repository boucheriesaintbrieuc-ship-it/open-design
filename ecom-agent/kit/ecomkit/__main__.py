"""CLI : python3 -m ecomkit <commande> ...  (ou ~/.claude/ecom-agent/bin/ecomkit)"""
from __future__ import annotations

import argparse
import json
import sys

from . import gtin, images, ledger, listing, pricing, slug, web


def jprint(o):
    print(json.dumps(o, ensure_ascii=False, indent=2, default=str))


def main(argv=None):
    ap = argparse.ArgumentParser(prog="ecomkit", description="Boîte à outils agent e-commerce")
    sp = ap.add_subparsers(dest="cmd", required=True)

    p = sp.add_parser("price", help="prix de revient, PV conseillé, marges, ROAS seuil")
    for f, d in [("achat", None), ("devise-taux", 1.0), ("transport", 0.0), ("taux-douane", 0.0), ("droit-forfaitaire", 0.0),
                 ("dedouanement", 0.0), ("emballage", 0.0), ("tva", 0.20), ("paiement-pct", 0.015), ("paiement-fixe", 0.25),
                 ("pub", 0.0), ("taux-retour", 0.0), ("cout-retour", 0.0), ("cible-mc", 0.20), ("pv-ttc", None)]:
        p.add_argument(f"--{f}", type=float, default=d, required=f == "achat")
    p.add_argument("--hors-ue", action="store_true")
    p.add_argument("--franchise-tva", action="store_true")
    p.add_argument("--concurrents", default="", help="prix TTC séparés par des virgules")

    p = sp.add_parser("ean", help="valider un GTIN/EAN")
    p.add_argument("codes", nargs="+")
    p = sp.add_parser("slug")
    p.add_argument("text")
    p = sp.add_parser("extract", help="données structurées d'une page produit (robots.txt respecté)")
    p.add_argument("url")
    p = sp.add_parser("sitemap")
    p.add_argument("url")
    p.add_argument("--pattern")
    p.add_argument("--limit", type=int, default=2000)
    p = sp.add_parser("detect", help="détecter la plateforme e-commerce d'un site")
    p.add_argument("url")
    p = sp.add_parser("img-check")
    p.add_argument("paths", nargs="+")
    p = sp.add_parser("img-pack", help="packshot carré fond blanc + webp/avif/jpg")
    p.add_argument("paths", nargs="+")
    p.add_argument("--name", required=True)
    p.add_argument("--out", default="./images-optimisees")
    p.add_argument("--size", type=int, default=1600)
    p.add_argument("--force-bg", action="store_true")
    p = sp.add_parser("img-dedupe")
    p.add_argument("paths", nargs="+")
    p = sp.add_parser("validate", help="contrôle qualité + conformité d'une fiche (exit 2 si bloquant)")
    p.add_argument("listing")
    p = sp.add_parser("dupcheck", help="doublons probables par nom (JSON [{id,name}] sur stdin ou fichier)")
    p.add_argument("name")
    p.add_argument("--existing", default="-")
    p.add_argument("--threshold", type=float, default=0.6)
    p = sp.add_parser("jsonld")
    p.add_argument("listing")
    p.add_argument("--shop", required=True)
    p = sp.add_parser("push", help="créer la fiche sur la boutique (dry-run sauf --apply)")
    p.add_argument("listing")
    p.add_argument("--platform", choices=["woocommerce", "shopify", "prestashop"], required=True)
    p.add_argument("--shop-id", required=True, help="nom logique de la boutique pour le registre")
    p.add_argument("--categories", default="", help="ids de catégories, séparés par des virgules")
    p.add_argument("--apply", action="store_true")
    p.add_argument("--publish", action="store_true")
    p = sp.add_parser("ledger", help="registre de traçabilité")
    p.add_argument("action", choices=["list", "export", "get"])
    p.add_argument("--shop")
    p.add_argument("--key")
    p.add_argument("--out", default="rapport-sourcing.xlsx")

    a = ap.parse_args(argv)

    if a.cmd == "price":
        c = pricing.CostInput(achat_ht=a.achat, devise_taux=a.devise_taux, transport_ht=a.transport, hors_ue=a.hors_ue,
                              taux_douane=a.taux_douane, droit_forfaitaire=a.droit_forfaitaire, frais_dedouanement=a.dedouanement,
                              emballage=a.emballage, tva=a.tva, franchise_tva=a.franchise_tva, paiement_pct=a.paiement_pct,
                              paiement_fixe=a.paiement_fixe, pub_par_commande=a.pub, taux_retour=a.taux_retour, cout_par_retour=a.cout_retour)
        r = pricing.evaluate(c, a.pv_ttc) if a.pv_ttc else pricing.price_for_target(c, a.cible_mc)
        out = pricing.as_dict(r)
        if a.concurrents:
            out["position_concurrentielle"] = pricing.competitor_position(r.pv_ttc, [float(x) for x in a.concurrents.split(",") if x.strip()])
        jprint(out)
        return 1 if any(x.startswith("BLOQUANT") for x in r.alertes) else 0
    if a.cmd == "ean":
        res = [gtin.validate(c) for c in a.codes]
        jprint(res)
        return 0 if all(r["valid"] for r in res) else 2
    if a.cmd == "slug":
        print(slug.slugify(a.text))
        return 0
    if a.cmd == "extract":
        try:
            r = web.fetch(a.url)
        except web.Blocked as e:
            jprint({"blocked": str(e)})
            return 3
        jprint(web.extract_product(r.text, a.url))
        return 0
    if a.cmd == "sitemap":
        jprint(web.sitemap_urls(a.url, a.pattern, a.limit))
        return 0
    if a.cmd == "detect":
        jprint(web.detect_platform(a.url))
        return 0
    if a.cmd == "img-check":
        jprint([images.quality_check(x) for x in a.paths])
        return 0
    if a.cmd == "img-pack":
        jprint([images.packshot(x, a.out, a.name, i + 1, size=a.size, force_bg=a.force_bg) for i, x in enumerate(a.paths)])
        return 0
    if a.cmd == "img-dedupe":
        jprint(images.dedupe(a.paths))
        return 0
    if a.cmd == "validate":
        r = listing.validate(listing.load(a.listing))
        jprint(r)
        return 0 if r["publiable"] else 2
    if a.cmd == "dupcheck":
        raw = sys.stdin.read() if a.existing == "-" else open(a.existing, encoding="utf-8").read()
        data = json.loads(raw)
        data = data.get("products", data) if isinstance(data, dict) else data
        res = listing.near_duplicates(a.name, data, a.threshold)
        jprint(res)
        return 4 if res else 0
    if a.cmd == "jsonld":
        jprint(listing.jsonld(listing.load(a.listing), a.shop))
        return 0
    if a.cmd == "push":
        from . import connectors
        L = listing.load(a.listing)
        qc = listing.validate(L)
        key = ledger.key_for(L)
        if not qc["publiable"]:
            jprint({"refus": "contrôle qualité bloquant", **qc})
            ledger.upsert(a.shop_id, key, product_name=L.get("name"), status="blocked_qc", qc_result=qc)
            return 2
        if a.apply and ledger.done(a.shop_id, key):
            jprint({"skip": "déjà créé (registre)", "entry": ledger.get(a.shop_id, key)})
            return 0
        cats = [int(x) for x in a.categories.split(",") if x.strip()]
        try:
            if a.platform == "woocommerce":
                if not a.apply:
                    res = {"dry_run": True, "product": connectors.build_woo_payload(L, cats, a.publish), "variations": connectors.build_woo_variations(L)}
                else:
                    res = connectors.Woo().create(L, cats, a.publish, dry_run=False)
            elif a.platform == "shopify":
                res = connectors.Shopify().create(L, a.publish, dry_run=False) if a.apply else {"dry_run": True, "input": connectors.build_shopify_input(L, a.publish)}
            else:
                res = connectors.PrestaShop().create(L, cats, a.publish, dry_run=False) if a.apply else {"dry_run": True, "xml": connectors.build_prestashop_xml(L, cats, publish=a.publish)}
        except connectors.Duplicate as e:
            ledger.upsert(a.shop_id, key, product_name=L.get("name"), status="duplicate", error=str(e))
            jprint({"doublon": str(e)})
            return 4
        sup = L.get("supplier") or {}
        ledger.upsert(a.shop_id, key, product_name=L.get("name"), manufacturer_ref=L.get("mpn"), ean=L.get("ean"),
                      supplier=sup.get("name"), supplier_url=sup.get("url"), alt_suppliers=L.get("alt_suppliers"),
                      purchase_ht=sup.get("purchase_ht"), shipping=sup.get("shipping"), landed_cost=(L.get("pricing") or {}).get("prix_revient"),
                      sale_price_ttc=(L.get("price") or {}).get("regular_ttc"), margin_est=(L.get("pricing") or {}).get("marge_contributive"),
                      spec_sources=L.get("sources"), image_sources_rights=[i.get("rights") for i in L.get("images") or []],
                      verified_at=L.get("verified_at"), shop_product_id=str(res.get("id", "")) if a.apply else "",
                      product_url=res.get("permalink") or res.get("handle") if a.apply else "",
                      status=("published" if a.publish else "created") if a.apply else "dry_run", qc_result=qc)
        jprint(res)
        return 0
    if a.cmd == "ledger":
        if a.action == "list":
            jprint(ledger.rows(a.shop))
        elif a.action == "get":
            jprint(ledger.get(a.shop, a.key))
        else:
            print(ledger.export(a.out, a.shop))
        return 0


if __name__ == "__main__":
    sys.exit(main())
