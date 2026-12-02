"""Fiche produit canonique (listing.json), contrôle qualité / conformité,
et génération JSON-LD schema.org Product.

Le contrôle renvoie des BLOQUANTS (publication interdite) et des AVERTISSEMENTS.
Il ne remplace pas un avis juridique : il vérifie la présence et la cohérence
des informations, pas leur véracité.
"""
from __future__ import annotations

import json
import re
from pathlib import Path

from . import gtin

# Familles réglementaires (UE / France). Champs exigés dans listing["compliance"].
RULES = {
    "general": {  # Règlement (UE) 2023/988 GPSR — vente en ligne, art. 19
        "required": ["fabricant_nom", "fabricant_adresse", "fabricant_contact",
                     "identifiant_produit", "avertissements_securite"],
        "if_non_eu_manufacturer": ["personne_responsable_ue"],
        "note": "GPSR : fabricant + responsable UE si fabricant hors UE, identification, avertissements/consignes en français.",
    },
    "electrique": {
        "extends": "general",
        "required": ["marquage_ce", "declaration_conformite_ue", "tension_puissance"],
        "note": "Basse tension 2014/35/UE, CEM 2014/30/UE, RoHS, DEEE (éco-participation si producteur), RED si radio.",
    },
    "jouet": {
        "extends": "general",
        "required": ["marquage_ce", "age_minimum", "avertissements_jouet"],
        "note": "Directive 2009/48/CE (nouveau règlement jouets en transition) : avertissements visibles AVANT achat.",
    },
    "cosmetique": {
        "extends": "general",
        "required": ["liste_inci", "personne_responsable_ue", "contenance", "pao_ou_dluo", "notification_cpnp"],
        "note": "Règlement (CE) 1223/2009 : personne responsable UE + notification CPNP obligatoires.",
    },
    "alimentaire": {
        "required": ["denomination_legale", "ingredients", "allergenes", "quantite_nette",
                     "dlc_ou_ddm_conditions", "conditions_conservation", "exploitant_nom_adresse",
                     "declaration_nutritionnelle"],
        "conditional": ["pays_origine", "mode_emploi", "titre_alcool"],
        "note": "Règlement INCO (UE) 1169/2011 art. 14 : infos obligatoires disponibles avant l'achat (sauf DLC). Langue française.",
    },
    "mobilite_electrique": {
        "extends": "electrique",
        "required": ["norme_en17128_ou_en15194", "batterie_capacite_wh", "notice_fr", "vitesse_max"],
        "note": "Hoverboards/trottinettes : EN 17128 (EDPM), règlement batteries (UE) 2023/1542, transport ADR/UN38.3 pour lithium.",
    },
}

REQUIRED_BASE = ["name", "slug", "sku", "primary_keyword", "seo_title", "meta_description",
                 "short_description", "long_description_html", "price", "images", "category_path"]


def _rules(family: str) -> dict:
    r = RULES[family]
    req = list(r.get("required", []))
    extra = list(r.get("if_non_eu_manufacturer", []))
    if "extends" in r:
        parent = _rules(r["extends"])
        req = parent["required"] + req
        extra = parent["extra"] + extra
    return {"required": req, "extra": extra}


def validate(listing: dict) -> dict:
    B, W = [], []
    for f in REQUIRED_BASE:
        if not listing.get(f):
            B.append(f"champ manquant : {f}")
    t = listing.get("seo_title") or ""
    if t and not (30 <= len(t) <= 65):
        W.append(f"balise title {len(t)} car. (viser 50-60)")
    md = listing.get("meta_description") or ""
    if md and not (110 <= len(md) <= 160):
        W.append(f"meta description {len(md)} car. (viser 140-155)")
    kw = (listing.get("primary_keyword") or "").lower()
    if kw and kw not in (listing.get("seo_title") or "").lower():
        W.append("mot-clé principal absent de la balise title")
    if listing.get("slug") and not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", listing["slug"]):
        B.append("slug invalide (minuscules, chiffres, tirets)")
    html = listing.get("long_description_html") or ""
    if html and "<h2" not in html:
        W.append("description longue sans H2")
    if len(re.sub("<[^>]+>", " ", html).split()) < 150:
        W.append("description longue < 150 mots")
    # EAN : jamais inventé ; absent = OK (identifier_exists=false), présent = doit être valide
    codes = [listing.get("ean")] + [v.get("ean") for v in listing.get("variants") or []]
    for c in filter(None, codes):
        r = gtin.validate(c)
        if not r["valid"]:
            B.append(f"EAN invalide {c} : {r.get('reason')}")
        if not listing.get("ean_source"):
            B.append(f"EAN {c} sans source vérifiée (ean_source)")
    skus = [listing.get("sku")] + [v.get("sku") for v in listing.get("variants") or []]
    if len([s for s in skus if s]) != len(set(s for s in skus if s)):
        B.append("SKU en double dans la fiche")
    for i, img in enumerate(listing.get("images") or []):
        if not img.get("alt"):
            B.append(f"image {i + 1} sans texte alternatif")
        rights = img.get("rights") or {}
        if not rights.get("verified"):
            B.append(f"image {i + 1} : droits de commercialisation non vérifiés")
    price = listing.get("price") or {}
    if price.get("sale_ttc") and price.get("regular_ttc") and price["sale_ttc"] >= price["regular_ttc"]:
        B.append("prix promo >= prix normal")
    if price.get("sale_ttc") and not price.get("reference_30j_ttc"):
        W.append("promo affichée : conserver le prix le plus bas des 30 jours précédents (art. L112-1-1 C. conso)")
    if listing.get("reviews_fabricated") or listing.get("stock_fabricated"):
        B.append("avis ou stock non issus de données réelles")
    # Conformité
    comp = listing.get("compliance") or {}
    fam = comp.get("family")
    if fam not in RULES:
        B.append(f"famille réglementaire inconnue ou absente ({fam}) : {sorted(RULES)}")
    else:
        rr = _rules(fam)
        for f in rr["required"]:
            if not comp.get(f):
                B.append(f"conformité {fam} : {f} manquant")
        if comp.get("fabricant_hors_ue"):
            for f in rr["extra"]:
                if not comp.get(f):
                    B.append(f"conformité {fam} : {f} requis (fabricant hors UE)")
    if comp.get("risque_contrefacon") or comp.get("marque_non_autorisee"):
        B.append("risque contrefaçon / marque sans autorisation de revente")
    if comp.get("rappel_safety_gate"):
        B.append("produit signalé sur Safety Gate / RappelConso")
    score = max(0, 100 - 15 * len(B) - 4 * len(W))
    return {"publiable": not B, "score": score, "bloquants": B, "avertissements": W}


def jsonld(listing: dict, shop_url: str, currency: str = "EUR") -> dict:
    price = listing.get("price") or {}
    offer_price = price.get("sale_ttc") or price.get("regular_ttc")
    url = f"{shop_url.rstrip('/')}/produit/{listing.get('slug')}/"
    d = {
        "@context": "https://schema.org", "@type": "Product",
        "name": listing.get("name"), "description": listing.get("short_description"),
        "sku": listing.get("sku"), "image": [i.get("url") for i in listing.get("images") or [] if i.get("url")],
        "url": url,
        "offers": {"@type": "Offer", "url": url, "priceCurrency": currency, "price": f"{offer_price:.2f}" if offer_price else None,
                   "availability": "https://schema.org/" + ("InStock" if (listing.get("stock") or {}).get("in_stock") else "OutOfStock"),
                   "itemCondition": "https://schema.org/NewCondition"},
    }
    if listing.get("brand"):
        d["brand"] = {"@type": "Brand", "name": listing["brand"]}
    if listing.get("ean"):
        d["gtin13"] = listing["ean"]
    if listing.get("mpn"):
        d["mpn"] = listing["mpn"]
    ship = listing.get("shipping") or {}
    if ship.get("cost_fr") is not None:
        d["offers"]["shippingDetails"] = {"@type": "OfferShippingDetails",
            "shippingRate": {"@type": "MonetaryAmount", "value": ship["cost_fr"], "currency": currency},
            "shippingDestination": {"@type": "DefinedRegion", "addressCountry": "FR"}}
    ret = listing.get("return_policy_days")
    if ret:
        d["offers"]["hasMerchantReturnPolicy"] = {"@type": "MerchantReturnPolicy", "applicableCountry": "FR",
            "returnPolicyCategory": "https://schema.org/MerchantReturnFiniteReturnWindow", "merchantReturnDays": ret}
    # Pas d'aggregateRating sans avis réels collectés sur le site
    return {k: v for k, v in d.items() if v not in (None, [], "")}


def load(path: str) -> dict:
    return json.loads(Path(path).read_text(encoding="utf-8"))


def near_duplicates(name: str, existing: list[dict], threshold: float = 0.6) -> list[dict]:
    """Doublons probables par similarité de nom normalisé (pour les catalogues sans SKU).
    existing : [{"id":…, "name":…}] (ex. sortie de wp_wc_list_products)."""
    from difflib import SequenceMatcher
    from .slug import slugify
    a = slugify(name, 12).replace("-", " ")
    out = []
    for p in existing:
        b = slugify(p.get("name", ""), 12).replace("-", " ")
        tok = len(set(a.split()) & set(b.split())) / max(1, len(set(a.split()) | set(b.split())))
        score = max(SequenceMatcher(None, a, b).ratio(), tok)
        if score >= threshold:
            out.append({**p, "similarity": round(score, 2)})
    return sorted(out, key=lambda x: -x["similarity"])
