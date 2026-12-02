# ecom-agent : agent e-commerce pour Claude Code

Recherche produit multilingue, sourcing international, calcul des prix et des marges, fiches SEO en français, traitement d'images, contrôle de conformité UE et création **en brouillon** sur WooCommerce, Shopify ou PrestaShop, avec traçabilité complète.

## Installation (sur chaque machine où tu utilises Claude Code)

```bash
git clone -b claude/awesome-goodall-dkd4mp https://github.com/boucheriesaintbrieuc-ship-it/open-design.git
cd open-design/ecom-agent && ./install.sh
```

Le script installe globalement dans `~/.claude` :

| Élément | Emplacement | Nombre |
|---|---|---|
| Skills | `~/.claude/skills/` | 16 (12 maison + 4 nexscope audités) |
| Sous-agents | `~/.claude/agents/` | 17 |
| Commandes | `~/.claude/commands/` | 25 |
| Kit Python `ecomkit` | `~/.claude/ecom-agent/bin/ecomkit` | prix, EAN, images, extraction, push, registre |
| Serveurs MCP (portée utilisateur) | `~/.claude.json` | Playwright et Fetch, plus ceux dont la clé est renseignée |
| Secrets | `~/.ecom-agent/.env` (chmod 600, hors git) | modèle : `env.example` |

Le script est idempotent. Il ne supprime rien : tout fichier existant qui diffère est sauvegardé dans `~/.claude/backups/ecom-agent-<date>/`. Après avoir ajouté une clé dans `~/.ecom-agent/.env`, relance `./install.sh` pour ajouter le serveur MCP correspondant.

Prérequis : Python ≥ 3.10 (requests, pillow, openpyxl, installés automatiquement), Node ≥ 18 (`npx`), `uv` (`uvx`) pour le serveur Fetch.

## Commandes

| Commande | Effet |
|---|---|
| `/find-product <nom\|EAN\|URL>` | identification exacte + recherche en 10 langues |
| `/reverse-product <image>` | identification à partir d'une photo |
| `/find-supplier`, `/find-manufacturer`, `/find-wholesaler`, `/china-sourcing`, `/europe-sourcing` | sourcing |
| `/find-cheapest` | meilleur prix **livré** pour la référence exacte |
| `/winning-products`, `/viral-products` | produits gagnants, notés /100 sur des données mesurées |
| `/competitor-analysis <URL>` | catalogue, prix, SEO, publicités, avis |
| `/create-product <produit>` | fiche complète validée, **sans** écriture sur la boutique |
| `/add-product <produit> [boutique]` | workflow en 20 étapes, création **en brouillon** |
| `/publish-product <ID>` | publication explicite après un nouveau contrôle qualité |
| `/product-seo`, `/product-images` | SEO ; images (packshot 1:1, WebP/AVIF, alt, droits) |
| `/import-catalog`, `/import-category`, `/bulk-add-products` | import massif avec reprise sans doublon |
| `/update-products`, `/sync-stock`, `/sync-prices` | mises à jour par plan de changements validé |
| `/check-products` | audit qualité et conformité (lecture seule) |
| `/export-excel` | rapport de sourcing au format xlsx |
| `/full-dropshipping` | recherche → fiche → brouillon → plan de synchronisation |

## Outil `ecomkit` (calculs déterministes)

```bash
K=~/.claude/ecom-agent/bin/ecomkit
$K price --achat 58 --devise-taux 0.128 --transport 4.5 --hors-ue --taux-douane 0.027 --pub 3 --cible-mc 0.20 --concurrents 19.99,24.9
$K ean 4006381333931
$K extract https://site/produit/x/            # JSON-LD/OG ; respecte robots.txt ; s'arrête sur CAPTCHA
$K detect https://site                        # plateforme + API disponibles
$K img-pack photo.jpg --name "Nom produit"    # 1600² centré fond blanc, webp/avif/jpg
$K validate listing.json                      # code de sortie 2 = publication bloquée
$K dupcheck "Nom" --existing produits.json    # doublons par nom (catalogues sans SKU)
$K push listing.json --platform woocommerce --shop-id ma-boutique --categories 969          # dry-run
$K push listing.json --platform woocommerce --shop-id ma-boutique --categories 969 --apply  # brouillon réel
$K ledger export --out rapport.xlsx
```

Définitions de marge implémentées (et testées) : **taux de marge** = marge brute / prix de revient ; **taux de marque** = marge brute / PV HT ; **marge contributive** = marge brute − paiement − publicité − provision retours ; **ROAS seuil** = PV TTC / marge contributive avant publicité.

## Architecture

```
/add-product ─► ecommerce-manager (sous-agent)
   ├─ en parallèle : product-hunter, *-sourcing-agent, product-data-agent, competitor-agent, image-agent
   └─ en séquence  : pricing → seo → copywriting → catalog-manager → compliance → quality-control
                      └─ si ecomkit validate = vert → website-integration-agent (MCP ou API, brouillon)
                                                     └─ registre SQLite ~/.ecom-agent/ledger.sqlite → rapport xlsx
```

Le registre stocke une clé d'idempotence par produit (EAN, sinon marque+MPN, sinon URL fournisseur). Un import interrompu reprend sans recréer ce qui existe déjà.

## Garde-fous (codés, pas seulement écrits)

- Statut brouillon par défaut sur les trois plateformes ; publication seulement avec `--publish` ou `/publish-product`.
- `push --apply` refuse toute fiche dont le contrôle qualité est bloquant : EAN invalide ou sans source, image sans alt ou sans droits vérifiés, champs GPSR/INCO/CE manquants, promo incohérente.
- Aucun `aggregateRating` n'est généré dans le JSON-LD : pas d'avis inventés.
- Packshot refusé si le fond n'est pas uni. L'agrandissement est plafonné à ×2.
- Collecte web : robots.txt respecté, une requête toutes les 2 s par domaine, arrêt sur 401/403/429/CAPTCHA (exception `Blocked`).
- Aucun secret dans le dépôt (`.gitignore`, `~/.ecom-agent/.env`).

## Tests

```bash
cd kit && python3 -m pytest -q     # 14 tests
```

## Provenance des Skills tierces

`product-review-analysis`, `google-shopping-optimization`, `market-gap-analysis` et `ecommerce-feed-management` proviennent de [nexscope-ai/eCommerce-Skills](https://github.com/nexscope-ai/eCommerce-Skills) (MIT). Elles ont été auditées (aucun code exécutable, aucun appel réseau) et leurs consignes promotionnelles ont été retirées. Voir `skills/VENDORED-nexscope.txt`.

Écartées après évaluation :
- les autres Skills nexscope, centrées sur Amazon/Etsy/TikTok Shop US et redondantes avec les Skills maison ;
- `AronLEEdev/product-research-skills`, qui dépend de Helium 10 (payant) et du modèle Amazon FBA ;
- les Skills `anthropics/skills` utiles (`xlsx`, `pdf`), déjà disponibles sur le compte.
