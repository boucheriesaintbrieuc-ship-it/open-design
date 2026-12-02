import json, os, sys, copy
from pathlib import Path
import pytest
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from ecomkit import gtin, pricing, slug, listing, images, web, ledger, sync, connectors
from ecomkit.__main__ import main

FIX = Path(__file__).parent / "fixtures"

def test_gtin():
    assert gtin.validate("4006381333931")["valid"]
    assert not gtin.validate("4006381333932")["valid"]
    assert gtin.validate("96385074")["valid"]
    assert not gtin.validate("abc")["valid"]

def test_slug():
    assert slug.slugify("Théière Marocaine en Inox de 1 L") == "theiere-marocaine-inox-1"

def test_pricing_definitions():
    c = pricing.CostInput(achat_ht=10, transport_ht=5, tva=0.2, paiement_pct=0, paiement_fixe=0)
    r = pricing.evaluate(c, 36.0)   # HT = 30 ; revient 15 ; marge 15
    assert r.pv_ht == 30 and r.prix_revient == 15 and r.marge_brute == 15
    assert r.taux_marge == 1.0      # 15/15 sur coût
    assert r.taux_marque == 0.5     # 15/30 sur PV HT
    assert r.roas_seuil_ttc == 2.4  # 36/15

def test_pricing_target_and_duties():
    c = pricing.CostInput(achat_ht=50, devise_taux=0.13, transport_ht=3, hors_ue=True, taux_douane=0.04,
                          paiement_pct=0.015, paiement_fixe=0.25, pub_par_commande=4, taux_retour=0.05, cout_par_retour=8)
    r = pricing.price_for_target(c, 0.20)
    assert r.droits_douane == round((50*0.13+3)*0.04, 2)
    assert r.taux_marge_contributive >= 0.20
    assert str(r.pv_ttc).endswith(".9")

def test_negative_margin_blocks():
    r = pricing.evaluate(pricing.CostInput(achat_ht=30, pub_par_commande=10), 29.9)
    assert any(a.startswith("BLOQUANT") for a in r.alertes)

def test_franchise_tva():
    r = pricing.evaluate(pricing.CostInput(achat_ht=10, franchise_tva=True, paiement_pct=0, paiement_fixe=0), 20)
    assert r.pv_ht == 20 and r.tva_collectee == 0

def test_listing_ok_and_blocks():
    L = listing.load(FIX / "listing_ok.json")
    assert listing.validate(L)["publiable"], listing.validate(L)
    bad = copy.deepcopy(L); bad["ean"] = "1234567890123"
    assert not listing.validate(bad)["publiable"]
    bad = copy.deepcopy(L); bad["images"][0]["rights"]["verified"] = False
    assert not listing.validate(bad)["publiable"]
    bad = copy.deepcopy(L); bad["compliance"] = {"family": "alimentaire"}
    r = listing.validate(bad); assert any("allergenes" in b for b in r["bloquants"])
    bad = copy.deepcopy(L); bad["compliance"]["fabricant_hors_ue"] = True
    assert any("personne_responsable_ue" in b for b in listing.validate(bad)["bloquants"])

def test_jsonld_no_fake_rating():
    d = listing.jsonld(listing.load(FIX / "listing_ok.json"), "https://shop.example")
    assert d["@type"] == "Product" and "aggregateRating" not in d and d["offers"]["price"] == "24.90"

def test_extract_jsonld():
    html = '''<html><head><title>T</title><script type="application/ld+json">{"@context":"https://schema.org","@graph":[{"@type":"Product","name":"Hoverboard X","sku":"HX1","gtin13":"4006381333931","brand":{"@type":"Brand","name":"B"},"image":["/a.jpg"],"offers":{"@type":"AggregateOffer","lowPrice":"199","priceCurrency":"EUR","offers":[{"@type":"Offer","price":"199","availability":"https://schema.org/InStock"}]}}]}</script></head></html>'''
    p = web.extract_product(html, "https://x.example/p")
    assert p["name"] == "Hoverboard X" and p["gtin"] == "4006381333931" and p["images"] == ["https://x.example/a.jpg"]
    assert any(o["availability"] == "InStock" for o in p["offers"])

def test_images(tmp_path):
    from PIL import Image, ImageDraw
    im = Image.new("RGB", (1400, 900), "white"); ImageDraw.Draw(im).rectangle((900, 200, 1200, 800), fill=(200, 30, 30))
    src = tmp_path / "src.png"; im.save(src)
    r = images.packshot(str(src), str(tmp_path / "out"), "Théière Test", 1, size=1200)
    assert r["ok"]
    out = Image.open(r["outputs"]["webp"]["path"]); assert out.size == (1200, 1200)
    bb = images.bbox_product(out.convert("RGB")); cx = (bb[0] + bb[2]) / 2
    assert abs(cx - 600) < 3   # centré
    noisy = Image.effect_noise((800, 800), 80).convert("RGB"); n = tmp_path / "noisy.png"; noisy.save(n)
    assert not images.packshot(str(n), str(tmp_path / "o2"), "x")["ok"]  # fond non uni refusé
    dup = tmp_path / "dup.jpg"; im.resize((700, 450)).save(dup)
    assert images.dedupe([str(src), str(dup), str(n)]) == [[str(src), str(dup)]]

def test_push_dry_run_and_ledger(tmp_path, monkeypatch, capsys):
    monkeypatch.setenv("ECOM_LEDGER", str(tmp_path / "l.sqlite"))
    assert main(["push", str(FIX / "listing_ok.json"), "--platform", "woocommerce", "--shop-id", "test", "--categories", "969"]) == 0
    out = json.loads(capsys.readouterr().out)
    assert out["dry_run"] and out["product"]["status"] == "draft"
    assert ledger.rows("test")[0]["status"] == "dry_run"
    assert main(["ledger", "export", "--out", str(tmp_path / "r.xlsx")]) == 0
    L = listing.load(FIX / "listing_ok.json")
    assert connectors.build_shopify_input(L)["status"] == "DRAFT"
    assert "<active>0</active>" in connectors.build_prestashop_xml(L, [3])

def test_push_refuses_blocked(tmp_path, monkeypatch):
    monkeypatch.setenv("ECOM_LEDGER", str(tmp_path / "l.sqlite"))
    L = listing.load(FIX / "listing_ok.json"); L["images"][0]["rights"]["verified"] = False
    p = tmp_path / "bad.json"; p.write_text(json.dumps(L))
    assert main(["push", str(p), "--platform", "woocommerce", "--shop-id", "t", "--apply"]) == 2

def test_sync_plan():
    feed = {"A": {"cost": 10, "stock": 50}, "B": {"cost": 20, "stock": 1}, "C": {"cost": 30, "stock": 5}}
    shop = {"A": {"id": 1, "price": 25.9, "stock": 40}, "B": {"id": 2, "price": 49.9, "stock": 3}, "C": {"id": 3, "price": 30, "stock": 5}, "D": {"id": 4}}
    pl = sync.plan(feed, shop, reprice=lambda c: round(c * 2.6, 2))
    assert {"sku": "A", "id": 1, "stock": 50, "price": 26.0} in pl["auto"]
    assert any(x["sku"] == "B" and x["stock"] == 0 for x in pl["auto"])
    assert any(x["sku"] == "C" for x in pl["revue_humaine"]) and pl["absents_du_flux"] == ["D"]

def test_near_duplicates():
    ex = [{"id": 7490, "name": "Théière Marocaine"}, {"id": 7512, "name": "Cafetière Italienne"}]
    r = listing.near_duplicates("Théière marocaine inox 1 L avec filtre", ex)
    assert r and r[0]["id"] == 7490 and all(x["id"] != 7512 for x in r)
