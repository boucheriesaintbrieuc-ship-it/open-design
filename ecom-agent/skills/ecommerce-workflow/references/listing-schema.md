# listing.json (format canonique)

```json
{
  "name": "", "slug": "", "sku": "", "ean": "", "ean_source": "", "mpn": "", "brand": "",
  "primary_keyword": "", "secondary_keywords": [], "seo_title": "", "meta_description": "",
  "short_description": "", "long_description_html": "<h2>…</h2><h3>…</h3>",
  "faq": [{"q": "", "a": ""}], "specs": {"Matière": ""}, "tags": [],
  "category_path": ["Parent", "Enfant"], "internal_links": [{"anchor": "", "url": ""}],
  "price": {"regular_ttc": 0, "sale_ttc": null, "reference_30j_ttc": null},
  "pricing": {"prix_revient": 0, "marge_contributive": 0},
  "stock": {"quantity": null, "in_stock": true, "source": "flux fournisseur 2026-12-02"},
  "variants": [{"attributes": {"Couleur": "Noir", "Taille": "M"}, "sku": "", "ean": "", "price_ttc": 0, "stock": null}],
  "images": [{"url": "", "path": "", "filename": "", "alt": "", "rights": {"source": "", "license": "", "verified": false}, "ia_generee": false}],
  "shipping": {"weight_kg": 0, "dims_cm": [0, 0, 0], "cost_fr": null, "delai": ""},
  "return_policy_days": 14,
  "compliance": {"family": "general|electrique|jouet|cosmetique|alimentaire|mobilite_electrique", "fabricant_hors_ue": false},
  "supplier": {"name": "", "url": "", "purchase_ht": 0, "shipping": 0, "moq": null, "dropshipping": null},
  "alt_suppliers": [{"name": "", "url": "", "purchase_ht": 0}],
  "sources": ["URL des caractéristiques"], "verified_at": "AAAA-MM-JJ"
}
```
Champs conformité exigés par famille : voir `kit/ecomkit/listing.py` (`RULES`).
