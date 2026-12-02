---
name: product-images
description: Traitement des images produits - recherche d'images, image officielle, matching visuel, téléchargement, contrôle qualité, détourage / suppression de fond, packshot fond blanc, recadrage, redimensionnement, centrage, upscaling, compression, conversion WebP et AVIF, renommage SEO, déduplication, galerie, images lifestyle et publicitaires IA, vérification des droits d'image. Utiliser pour /product-images et les étapes 7, 12.
---

# Images produit

## Règles
Produit strictement identique à la référence vendue · carré 1:1 · centré · fond blanc (packshot principal) · ≥ 1200 px (zoom) · WebP (+AVIF, JPG secours) · nom de fichier SEO · aucun texte/logo ajouté sur l'image principale · aucune retouche modifiant le produit · droits vérifiés.

## Sources par ordre de légitimité
1. Kit média / espace presse du fabricant ou de la marque (licence revendeur).
2. Fournisseur/grossiste qui accorde l'usage (écrit, mail ou CGV) — consigner la preuve dans `rights`.
3. Photos maison.
4. Banques d'images libres (pour lifestyle uniquement, jamais comme photo du produit).
Interdit : images de concurrents, de marketplaces, résultats Google Images sans licence.

## Pipeline
```bash
ecomkit img-check *.jpg                         # résolution, netteté, fond uni, dhash
ecomkit img-dedupe *.jpg                        # doublons perceptuels
ecomkit img-pack a.jpg b.jpg --name "Théière marocaine inox 1L" --out ./img   # 1600² webp/avif/jpg
```
`img-pack` refuse un fond non uni. Détourage : MCP higgsfield `remove_background` (crédits — accord requis) ou `rembg` local (`pip install rembg`, open source) → **contrôle visuel** (lire l'image produite) → relancer avec `--force-bg`.
Upscaling ≤ x2 (au-delà, détails inventés) : préférer chercher une source plus grande ; IA upscale (higgsfield `upscale_image`) seulement avec vérification visuelle.

## Lifestyle / publicitaire (complémentaire)
Génération IA (higgsfield `generate_image`, ElevenLabs `creative_generate_image`) à partir du packshot comme référence ; prompt : contexte d'usage réaliste, **ne pas modifier forme, couleur, logo, accessoires** ; comparer au packshot ; marquer `ia_generee: true` ; jamais en position 1 ; coût annoncé avant génération.

## Sortie
Pour chaque image : fichier, dimensions, poids, alt (FR), source, licence, `verified`.
