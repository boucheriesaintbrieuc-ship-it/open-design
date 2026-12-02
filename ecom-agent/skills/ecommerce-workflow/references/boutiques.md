# Boutiques détectées (2026-12-02)

| Boutique | Plateforme | Accès agent | Notes |
|---|---|---|---|
| epicerie-saintbrieuc.fr (O'Market) | WordPress 7.1.5 + WooCommerce 11.3.1, Yoast SEO 29 | MCP `Epicerie_Saint_Brieuc_WordPress` (wp_wc_create_product, wp_wc_create_product_variation, wp_upload_media_from_url, wp_ability_yoast_seo_update_post_seo_data) | EUR, FR ; **calcul des taxes WooCommerce désactivé** → prix saisis tels qu'affichés (TTC) ; catégories alimentaires (INCO) + Bazar Oriental (GPSR) ; slug produit `/produit/<slug>/` ; ton éditorial : concret, local (Saint-Brieuc, retrait 48 av. Loucheur), pas de superlatifs creux. Expédition : Sendcloud, Boxtal, WCMultiShipping (ne pas toucher). |
| hover-store.fr | WooCommerce (API wc/v3 exposée) | MCP `Hover_Store` (chercher_produits, voir_produit, modifier_produit — pas de création) | Hoverboards/hoverkarts → famille `mobilite_electrique`. Création : clé REST `WOO_*` requise (voir ACCES-MANQUANTS). |
| Shopify (compte connecté) | Shopify | MCP `plugin:small-business:shopify` | Ré-authentification requise (/mcp). |

Relancer la détection : `ecomkit detect https://site`, puis lister catégories/attributs via MCP avant toute création.
