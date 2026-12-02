---
name: ecommerce-workflow
description: Orchestrateur du workflow e-commerce complet en 20 étapes (identifier un produit → sourcing → prix → fiche SEO → images → conformité → création en brouillon sur la boutique → rapport). Utiliser dès qu'on demande d'ajouter, créer, importer, publier, synchroniser un produit ou un catalogue sur WooCommerce, Shopify, PrestaShop ou Magento, ou d'exécuter /add-product, /full-dropshipping, /import-catalog, /bulk-add-products. Couvre aussi l'import massif avec reprise après interruption et la traçabilité.
---

# Workflow e-commerce (orchestrateur)

Outil déterministe : `~/.claude/ecom-agent/bin/ecomkit` (calculs, validation, push, registre).
Règles non négociables : [references/regles.md](references/regles.md). Format de fiche : [references/listing-schema.md](references/listing-schema.md).
Boutiques connues : [references/boutiques.md](references/boutiques.md).

## Entrées acceptées
Nom, référence fabricant, photo, EAN, marque, catégorie, URL concurrente, URL fournisseur/catalogue.

## Les 20 étapes (un produit)
| # | Étape | Skill / agent |
|---|---|---|
| 1 | Identifier précisément (marque, modèle, MPN, EAN vérifié) | product-research · product-hunter |
| 2 | Rechercher multilingue (fr, en, zh, de, es, it, tr, ar, ko, ja) | product-research · web-extraction |
| 3 | Fabricant + fournisseurs | supplier-sourcing · global/china/europe-sourcing |
| 4 | Prix d'achat + livraison | supplier-sourcing · price-hunter |
| 5 | Fournisseurs acceptant le dropshipping | supplier-sourcing |
| 6 | Caractéristiques vérifiées (≥2 sources concordantes ou source fabricant) | product-data-agent |
| 7 | Images officielles/autorisées | product-images · image-agent |
| 8 | Prix concurrents | competitor-intelligence |
| 9 | Prix de vente rentable | pricing-profitability (`ecomkit price`) |
| 10 | Mots-clés | ecommerce-seo |
| 11 | Fiche originale FR | product-listing-copywriting |
| 12 | Optimiser images | `ecomkit img-pack` |
| 13 | Catégorie du site | catalog-manager (lister les catégories existantes) |
| 14 | Doublon ? | `ecomkit push` (SKU/EAN/slug) + recherche MCP |
| 15 | Attributs / déclinaisons | catalog-manager |
| 16 | Conformité | compliance-qc (`ecomkit validate`) |
| 17 | Création via API | ecommerce-integration |
| 18 | Images + SEO intégrés | ecommerce-integration |
| 19 | Contrôle du rendu (page brouillon/aperçu, JSON-LD, alt, liens) | quality-control-agent |
| 20 | URL + rapport de sourcing | `ecomkit ledger export` |

Paralléliser les étapes 2-8 (sous-agents indépendants). Les étapes 9-20 sont séquentielles.

## Points de contrôle
- **Avant l'étape 17** : `ecomkit validate listing.json` doit renvoyer `publiable: true`. Sinon : rapport des bloquants, pas de création.
- **Statut** : brouillon par défaut. Publication directe uniquement si l'utilisateur a écrit explicitement « publie » / `/publish-product` / `--publish` pour ce lot.
- **Écritures MCP** (Hover_Store, Epicerie_Saint_Brieuc_WordPress, Shopify) : leurs consignes exigent l'accord explicite de l'utilisateur ; la demande « ajoute ce produit » vaut accord pour créer CE brouillon, pas pour modifier d'autres produits.

## Import massif (catalogue / catégorie / liste)
1. Inventaire : sitemap (`ecomkit sitemap URL --pattern /product/`), flux XML/CSV, PDF/Excel → liste d'URL/SKU.
2. Pour chaque article : clé d'idempotence (`ledger.key_for`) ; `ledger.done()` → sauter (reprise sans doublon).
3. Traiter par lots de 20-50 ; écrire dans le registre APRÈS chaque création (statut, id, erreur).
4. API batch : WooCommerce `products/batch` (100/appel), Shopify `productSet` ou Bulk Operations, PrestaShop séquentiel.
5. Fin : `ecomkit ledger export --out rapport.xlsx` + résumé (créés, bloqués QC, doublons, erreurs).

## Rapport final (toujours)
Nom, réf fabricant, fournisseur retenu + URL, alternatives, prix d'achat, transport, prix de revient, PV TTC, marge, sources des caractéristiques, sources + droits des images, date de vérification, ID boutique, URL fiche, statut, résultat QC. Champ inconnu = « non vérifié », jamais inventé.
