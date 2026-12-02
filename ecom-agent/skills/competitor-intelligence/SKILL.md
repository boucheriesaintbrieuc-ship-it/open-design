---
name: competitor-intelligence
description: Analyse concurrentielle e-commerce - competitor analysis, produits et catalogues concurrents, surveillance des prix, analyse Shopify/WooCommerce concurrents, Amazon, Temu, eBay, Cdiscount, marketplaces, SEO concurrent, publicités Facebook/Meta, TikTok, Google Ads, créations publicitaires, avis clients, tendances réseaux sociaux. Utiliser pour /competitor-analysis et l'étape 8 du workflow.
---

# Veille concurrentielle

1. **Identifier** : Google Shopping FR + requête principale, marketplaces (Amazon.fr, Cdiscount, ManoMano, Fnac/Darty, Temu, eBay.fr), boutiques indépendantes (`ecomkit detect` pour la plateforme).
2. **Catalogue concurrent** : Shopify → `https://boutique/products.json?limit=250&page=N` (public) ; WooCommerce → Store API ; sinon sitemap + `ecomkit extract`. Respect robots.txt et débit.
3. **Prix** : tableau prix TTC, frais de port, délai, stock, promo, date → `ecomkit price ... --concurrents p1,p2,p3` pour se positionner.
4. **SEO concurrent** : title/H1/meta, structure Hn, longueur, données structurées, mots-clés positionnés (Ahrefs/Semrush/DataForSEO si clé ; sinon SERP manuelle).
5. **Publicités** : Bibliothèque publicitaire Meta (pays FR, date de début, nb de variantes = signal de rentabilité), TikTok Creative Center, Centre de transparence Google Ads. Décrire angles, accroches, offres ; ne pas réutiliser leurs visuels.
6. **Avis** : extraire irritants et attentes (thèmes, fréquence) → alimentent FAQ et arguments. Citer anonymement, ne pas copier.
7. **Synthèse** : forces/faiblesses, prix cible, angle différenciant, lacunes de contenu exploitables.
Surveillance récurrente : proposer une tâche planifiée (MCP TinyFish monitor ou script `ecomkit extract` + cron) — seulement si l'utilisateur la demande.
