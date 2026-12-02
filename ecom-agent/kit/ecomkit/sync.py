"""Synchronisation fournisseur -> boutique : calcule un PLAN de changements
(prix, stock, disponibilité) à partir d'un flux fournisseur (CSV/JSON/XML
déjà téléchargé via accès autorisé) et de l'état boutique. N'exécute rien :
l'application passe par le connecteur avec --apply.

Garde-fous : variation de prix > seuil => revue humaine ; prix de vente
recalculé par pricing (jamais sous le prix de revient) ; stock fournisseur
<= tampon => rupture côté boutique.
"""
from __future__ import annotations

import csv
import json
from pathlib import Path


def load_feed(path: str, sku_col="sku", price_col="price", stock_col="stock") -> dict:
    p = Path(path)
    if p.suffix == ".json":
        items = json.loads(p.read_text(encoding="utf-8"))
    else:
        sample = p.read_text(encoding="utf-8-sig")[:2048]
        dialect = csv.Sniffer().sniff(sample, delimiters=";,\t")
        items = list(csv.DictReader(p.open(encoding="utf-8-sig"), dialect=dialect))
    out = {}
    for it in items:
        sku = str(it.get(sku_col, "")).strip()
        if sku:
            def num(v):
                try:
                    return float(str(v).replace(",", "."))
                except (TypeError, ValueError):
                    return None
            out[sku] = {"cost": num(it.get(price_col)), "stock": num(it.get(stock_col))}
    return out


def plan(feed: dict, shop: dict, reprice, max_change_pct=15.0, stock_buffer=2) -> dict:
    """shop: {sku: {"id":..,"price":..,"stock":..}} ; reprice(cost)->prix TTC."""
    changes, review, missing = [], [], []
    for sku, s in shop.items():
        f = feed.get(sku)
        if not f:
            missing.append(sku)
            continue
        ch = {"sku": sku, "id": s.get("id")}
        if f["stock"] is not None:
            new_stock = int(f["stock"]) if f["stock"] > stock_buffer else 0
            if new_stock != s.get("stock"):
                ch["stock"] = new_stock
        if f["cost"]:
            new_price = reprice(f["cost"])
            old = s.get("price") or 0
            if old and abs(new_price - old) / old * 100 > max_change_pct:
                review.append({**ch, "old_price": old, "new_price": new_price, "reason": f"variation > {max_change_pct}%"})
                ch.pop("price", None)
            elif abs(new_price - old) >= 0.01:
                ch["price"] = new_price
        if len(ch) > 2:
            changes.append(ch)
    return {"auto": changes, "revue_humaine": review, "absents_du_flux": missing}
