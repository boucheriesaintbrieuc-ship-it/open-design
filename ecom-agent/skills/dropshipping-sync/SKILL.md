---
name: dropshipping-sync
description: Synchronisation dropshipping - gestion des commandes dropshipping, synchronisation stocks et prix fournisseurs, mapping produits et variantes fournisseur, surveillance disponibilité, ruptures, changements de prix, exécution et suivi des commandes, numéros de suivi, API commande fournisseur, automatisation, webhooks. Utiliser pour /sync-stock, /sync-prices et la surveillance fournisseur.
---

# Synchronisation fournisseurs

## Architecture
```
Flux fournisseur (API/CSV/XML autorisé) ─► normalisation ─► mapping SKU boutique↔fournisseur (table)
   ─► ecomkit sync.plan(feed, état boutique, reprice) ─► { auto, revue_humaine, absents_du_flux }
   ─► application : WooCommerce products/batch | Shopify productVariantsBulkUpdate | MCP
   ─► registre + rapport
```
- Mapping : `~/.ecom-agent/mapping.csv` (sku_boutique; fournisseur; sku_fournisseur; variante).
- Reprix : fonction `pricing.price_for_target` avec les paramètres de la fiche (jamais sous le prix de revient).
- Seuils : variation de prix > 15 % → revue humaine ; stock ≤ tampon (2) → rupture côté boutique.
- Fréquence : stock 1-4×/jour, prix 1×/jour ; planification uniquement si l'utilisateur la demande.
- Webhooks boutique (commande créée) → préparer la commande fournisseur en **brouillon** ; **aucun passage de commande ni paiement sans accord explicite** par commande (ou règle écrite de l'utilisateur précisant plafond et fournisseur).
- Suivi : numéros de suivi fournisseur → note de commande + statut (MCP Hover_Store `ajouter_suivi_colis`, Sendcloud tracking) — action d'écriture : accord requis.

## Sources compatibles
CJdropshipping API, BigBuy API, vidaXL feed, AliExpress Dropshipping API, flux CSV/XML grossistes, Syncee/Spocket (apps). Sans accès compatible : pas de sync automatique, rapport manuel.
