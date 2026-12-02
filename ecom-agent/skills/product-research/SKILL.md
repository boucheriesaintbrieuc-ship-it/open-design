---
name: product-research
description: Recherche et identification de produits - product-research, winning/trending/viral product research, global/deep product search, exact product finder, identification de modèle et de référence, recherche par EAN/code-barres, recherche inversée par image et matching visuel, produits alternatifs, comparaison de produits et de prix, produit le moins cher, niches gagnantes, opportunité, saturation de marché, demande, prévision de tendance, validation produit. Utiliser pour /find-product, /reverse-product, /winning-products, /viral-products, /find-cheapest.
---

# Recherche produit

## 1. Identification exacte (avant toute autre étape)
Construire une **carte d'identité** ; chaque champ porte sa source et un niveau de confiance (confirmé = ≥2 sources indépendantes ou source fabricant) :
marque · modèle commercial · référence fabricant (MPN) · EAN/GTIN (`ecomkit ean`) · variantes (couleur, taille, capacité, version) · année/génération · dimensions/poids.

Selon l'entrée :
- **EAN** : `ecomkit ean CODE` (checksum) → recherche web `"CODE"` ; Open Food Facts API pour l'alimentaire (`https://world.openfoodfacts.org/api/v2/product/CODE.json`) ; UPCitemdb (`/prod/trial/lookup?upc=`, 100 req/j gratuit). Le préfixe GS1 indique l'organisme d'attribution, PAS le pays d'origine.
- **Photo** : décrire les éléments distinctifs (logo, forme, connectique, étiquettes, texte) → Google Lens / Bing Visual Search via navigateur Playwright si l'utilisateur fournit l'image ; sinon recherche textuelle multi-langue des attributs + `site:alibaba.com`/`site:1688.com`. Ne jamais conclure « identique » sans correspondance de ≥3 détails physiques.
- **URL concurrente** : `ecomkit extract URL` (JSON-LD) → marque/MPN/GTIN.
- **Nom vague** : proposer 2-4 candidats avec différences, demander confirmation si l'écart change le prix/la conformité.

## 2. Recherche multilingue
Traduire le nom générique + attributs clés. Gabarits :
| Langue | Exemple « théière marocaine inox 1L » |
|---|---|
| zh | 摩洛哥茶壶 不锈钢 1L 批发 / 厂家 |
| en | moroccan teapot stainless steel 1L wholesale / manufacturer |
| tr | Fas çaydanlığı paslanmaz çelik toptan |
| ar | إبريق شاي مغربي ستانلس ستيل جملة |
| de / es / it | Großhandel / mayorista / ingrosso + nom |
| ko / ja | 도매 / 卸売 + nom |
Outils, par ordre de coût : WebSearch (standard) → MCP fetch/Playwright → TinyFish search (crédits) → Exa/Tavily/Brave si clé.

## 3. Produits gagnants / viraux / tendances
Signaux mesurables uniquement, chacun daté et sourcé :
- Demande : Google Trends (12 mois + 5 ans, FR), volume mots-clés (DataForSEO/Ahrefs si clé, sinon autocomplete + Keyword Planner).
- Viralité : Bibliothèque publicitaire Meta (ads actives > 30 j, nb de variantes), TikTok Creative Center (top products, hashtags FR), Amazon Movers & Shakers / Best Sellers (lecture humaine ou API).
- Concurrence/saturation : nb de boutiques FR sur la requête Google Shopping, nb d'annonces Meta actives, écart de prix, notes des leaders.
- Marge : `ecomkit price` avec prix fournisseur réel.
Grille de score /100 : demande 25 · tendance 15 · marge 25 · saturation inverse 15 · faisabilité logistique/conformité 20. Toute note sans donnée = 0, pas d'estimation.

## 4. Comparaison / alternatives / moins cher
Tableau : produit · vendeur · prix TTC livré France · délai · garantie · source · date. « Le moins cher » = prix **livré**, même référence exacte, vendeur fiable.

## 5. Validation (GO / À TESTER / NON)
GO si : marge contributive ≥ 20 % après pub estimée, conformité faisable, ≥1 fournisseur fiable avec délai ≤ 10 j vers FR ou stock UE, demande stable/croissante. Expliquer chaque critère.
