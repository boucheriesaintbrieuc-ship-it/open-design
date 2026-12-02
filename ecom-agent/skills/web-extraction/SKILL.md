---
name: web-extraction
description: Navigation et extraction web conformes - web research, deep web research, browser automation (Playwright), web scraping et crawling respectueux, pages JavaScript dynamiques, données structurées (JSON-LD, OpenGraph, microdata), pages produit, catalogues e-commerce, variantes, spécifications, images, vidéos, prix, stocks, avis, recherche multilingue, catalogues PDF/Excel/CSV/XML, API, sitemaps, pagination. Utiliser dès qu'il faut récupérer des données d'un site ou d'un fichier fournisseur.
---

# Extraction web

## Ordre de préférence (le moins intrusif d'abord)
1. **API officielle / flux** fourni par le site (feed CSV/XML, API partenaire, Shopify `/products.json` public, WooCommerce Store API `/wp-json/wc/store/v1/products` public).
2. **Données structurées** de la page : `ecomkit extract URL` (JSON-LD/OG/microdata ; robots.txt respecté ; 1 req/2 s).
3. **Sitemap** : `ecomkit sitemap https://site/sitemap.xml --pattern "/produit/|/products/"`.
4. **Page rendue JS** : MCP Playwright (`browser_navigate`, `browser_snapshot`) — lecture uniquement, pas de soumission de formulaire, pas de connexion.
5. **Services sous licence** (Firecrawl, Apify, Bright Data, TinyFish) : seulement si clé fournie et coût accepté.

## Arrêts obligatoires
CAPTCHA, 403/429, mur de connexion, CGU interdisant l'extraction automatisée, `Disallow` robots → arrêt et proposer une alternative (API, contact fournisseur, saisie manuelle). `ecomkit` lève `Blocked` et sort en code 3.

## Fichiers fournisseurs
- CSV/Excel : pandas/openpyxl ; détecter séparateur et encodage ; mapper colonnes → listing.json ; journaliser les colonnes non mappées.
- XML (Google Shopping, PrestaShop, flux propriétaires) : `xml.etree` itératif (`iterparse`) pour les gros flux.
- PDF : skill `pdf` (tableaux) ; vérifier chaque prix extrait sur 5 lignes au hasard.
- Pagination : suivre `rel=next` / paramètres `page=` avec plafond explicite et déduplication par URL canonique.

## Sortie
JSON par produit : champs + `source_url` + `source_type` (api|jsonld|og|dom|fichier) + `fetched_at`. Ne jamais compléter un champ absent par supposition.
