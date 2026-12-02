---
name: ecommerce-integration
description: Intégration directe sur les boutiques - détection de plateforme, API e-commerce, WordPress/WooCommerce (REST API, création/mise à jour produit, import en masse, variations, catégories, médias, SEO Yoast), PrestaShop (webservice, combinaisons, catégories, images), Shopify (Admin GraphQL, productSet, variantes, collections, metafields, médias), Magento, intégration personnalisée, import CSV, synchronisation, détection de doublons, stocks, prix, contrôle qualité. Utiliser pour /add-product, /publish-product, /update-products, /bulk-add-products, /import-category.
---

# Intégration boutique

## 1. Choisir le canal (dans cet ordre)
1. **MCP déjà connecté** (voir ecommerce-workflow/references/boutiques.md) — pas de clé à gérer.
   - O'Market : `wp_wc_list_product_categories`, `wp_wc_list_product_attributes`, `wp_wc_list_products` (doublons), `wp_upload_media_from_url`, `wp_wc_create_product` (status `draft`), `wp_wc_create_product_variation`, `wp_ability_yoast_seo_update_post_seo_data`, `wp_create_preview_link`.
   - Hover Store : lecture/modification seulement (pas de création) → API REST.
   - Shopify : `graphql_mutation` productSet (charger la skill MCP Shopify avant).
2. **API REST/GraphQL via ecomkit** : `ecomkit push listing.json --platform woocommerce|shopify|prestashop --shop-id NOM --categories 12,34` (dry-run) puis `--apply`. Le payload dry-run sert aussi d'argument aux outils MCP.
3. **CSV d'import natif** (WooCommerce importer, Shopify CSV, PrestaShop) quand aucune API n'est disponible.
Magento 2 : REST `/rest/V1/products` (token d'intégration) — même logique, payload à construire.

## 2. Avant écriture
- `ecomkit validate` vert.
- Catégories, marques, attributs : réutiliser l'existant (lister) ; créer uniquement ce qui manque, en le signalant.
- Doublon : SKU → EAN → slug → titre proche. Si existe : proposer mise à jour, ne pas recréer.

## 3. Écriture
Statut `draft` (Woo) / `DRAFT` (Shopify) / `active=0` (Presta). Images par URL (media upload) avec alt. SEO : métas Yoast ou `seo{}` Shopify. Variantes : attributs globaux si existants.

## 4. Après écriture
Lien d'aperçu (`wp_create_preview_link`) → contrôle visuel (Playwright screenshot) : titre, prix, galerie, variantes, description, JSON-LD unique. Registre : `ecomkit` le fait pour `push` ; pour un push MCP, appeler `python3 -c "from ecomkit import ledger; ledger.upsert(...)"` ou consigner dans le rapport.

## Limites de permission
Clés API : produits/médias en lecture-écriture uniquement. Jamais : thèmes, paiements, livraison, taxes, clients, commandes, réglages.
