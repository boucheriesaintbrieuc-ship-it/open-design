"""Registre de traçabilité + reprise après interruption (SQLite).

Une ligne par (boutique, clé d'idempotence). Clé = EAN vérifié, sinon
référence fabricant, sinon URL fournisseur normalisée. Un import interrompu
reprend en sautant les clés déjà au statut 'created'/'updated'.
Emplacement : $ECOM_LEDGER ou ~/.ecom-agent/ledger.sqlite (hors dépôt git).
"""
from __future__ import annotations

import csv
import json
import os
import sqlite3
from datetime import datetime, timezone
from pathlib import Path

COLS = ["shop", "idem_key", "product_name", "manufacturer_ref", "ean", "supplier", "supplier_url",
        "alt_suppliers", "purchase_ht", "shipping", "landed_cost", "sale_price_ttc", "margin_est",
        "spec_sources", "image_sources_rights", "verified_at", "shop_product_id", "product_url",
        "status", "qc_result", "error", "updated_at"]


def path() -> Path:
    p = Path(os.environ.get("ECOM_LEDGER", Path.home() / ".ecom-agent" / "ledger.sqlite"))
    p.parent.mkdir(parents=True, exist_ok=True)
    return p


def conn():
    c = sqlite3.connect(path())
    c.execute(f"CREATE TABLE IF NOT EXISTS products ({', '.join(c_ + ' TEXT' for c_ in COLS)}, PRIMARY KEY(shop, idem_key))")
    return c


def key_for(L: dict) -> str:
    if L.get("ean"):
        return f"ean:{L['ean']}"
    if L.get("mpn") and L.get("brand"):
        return f"mpn:{L['brand'].lower()}:{L['mpn'].lower()}"
    s = (L.get("supplier") or {}).get("url") or L.get("sku") or L.get("slug")
    return f"src:{s.split('?')[0].rstrip('/').lower()}"


def get(shop: str, key: str) -> dict | None:
    with conn() as c:
        c.row_factory = sqlite3.Row
        r = c.execute("SELECT * FROM products WHERE shop=? AND idem_key=?", (shop, key)).fetchone()
        return dict(r) if r else None


def done(shop: str, key: str) -> bool:
    r = get(shop, key)
    return bool(r and r["status"] in ("created", "updated", "published"))


def upsert(shop: str, key: str, **fields) -> None:
    fields = {k: (json.dumps(v, ensure_ascii=False) if isinstance(v, (dict, list)) else v) for k, v in fields.items() if k in COLS}
    fields["updated_at"] = datetime.now(timezone.utc).isoformat(timespec="seconds")
    with conn() as c:
        c.execute("INSERT OR IGNORE INTO products(shop, idem_key) VALUES(?,?)", (shop, key))
        sets = ", ".join(f"{k}=?" for k in fields)
        c.execute(f"UPDATE products SET {sets} WHERE shop=? AND idem_key=?", (*fields.values(), shop, key))


def rows(shop: str | None = None) -> list[dict]:
    with conn() as c:
        c.row_factory = sqlite3.Row
        q = "SELECT * FROM products" + (" WHERE shop=?" if shop else "") + " ORDER BY updated_at DESC"
        return [dict(r) for r in c.execute(q, (shop,) if shop else ())]


def export(out: str, shop: str | None = None) -> str:
    data = rows(shop)
    if out.endswith(".xlsx"):
        from openpyxl import Workbook
        from openpyxl.styles import Font
        wb = Workbook()
        ws = wb.active
        ws.title = "Sourcing"
        ws.append(COLS)
        for c in ws[1]:
            c.font = Font(bold=True)
        for r in data:
            ws.append([r.get(k) for k in COLS])
        ws.freeze_panes = "A2"
        ws.auto_filter.ref = ws.dimensions
        wb.save(out)
    else:
        with open(out, "w", newline="", encoding="utf-8-sig") as f:
            w = csv.DictWriter(f, fieldnames=COLS, delimiter=";")
            w.writeheader()
            w.writerows(data)
    return out
