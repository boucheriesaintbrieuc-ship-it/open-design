---
name: ecommerce-seo
description: SEO e-commerce - audit SEO, recherche de mots-clés (longue traîne, intention de recherche), optimisation fiche produit et catégorie, balise title, meta description, URL, maillage interne, schema.org Product et données structurées, rich snippets, alt et SEO des images, contenu dupliqué, canonical, Google Shopping et flux Merchant Center, SEO programmatique, local, international, audit de contenu. Utiliser pour /product-seo et les étapes 10, 18.
---

# SEO e-commerce

## Livrables par fiche (tous obligatoires)
| Élément | Règle |
|---|---|
| Mot-clé principal | Volume/intention vérifiés ; intention transactionnelle |
| Mots-clés secondaires | 3-8 : variantes, longue traîne, attributs (« 1 litre », « inox ») |
| URL | `ecomkit slug "…"` ≤ 6 mots, sans stop-words, stable |
| Title | 50-60 car., mot-clé au début, marque boutique en fin |
| Meta description | 140-155 car., bénéfice + preuve + incitation |
| H1 | = nom produit ; H2/H3 voir copywriting |
| Alt images | décrit l'image réelle + mot-clé si naturel, ≤ 125 car., unique par image |
| Nom fichier image | slug + index (`img-pack` le fait) |
| JSON-LD Product | `ecomkit jsonld listing.json --shop URL` ; Yoast/WooCommerce en génèrent déjà un : **ne pas dupliquer**, compléter les champs (gtin, brand, shippingDetails, return policy) via les métadonnées produit |
| Liens internes | 2-4 : catégorie parente, produits complémentaires, guide/article |

## Mots-clés
Sources : DataForSEO / Ahrefs / Semrush (si clé), Google Search Console du site (Easy MCP AI expose GSC sur epicerie-saintbrieuc.fr), autocomplete Google, « Autres questions posées », recherches associées. Classer par intention ; un mot-clé principal = une seule page (anti-cannibalisation : chercher via MCP les pages déjà positionnées).

## Catégories
Texte d'intro utile (choix, critères, guides) + FAQ ; éviter le bloc générique ; liens vers sous-catégories.

## Contrôles
Contenu dupliqué (variantes = un produit variable, pas N fiches), canonical sur la fiche parent, pagination indexable, pas de noindex accidentel en brouillon→publié, Merchant Center : GTIN valide ou `identifier_exists=no`, prix/dispo identiques page/flux.

Audit de site : skill `seo-complet-agricidaniel` / `marketing:seo-audit` si disponibles.
