---
name: pricing-profitability
description: Prix et rentabilité - calcul de marge, stratégie de prix e-commerce, prix automatique, prix basé sur la concurrence, markup/coefficient, TVA, frais de port, commissions de paiement, coût publicitaire, ROAS seuil de rentabilité, CAC, rentabilité produit, conversion de devises, promotions, remises par quantité. Utiliser à chaque fois qu'un prix de vente, une marge ou un bénéfice est demandé (étape 9).
---

# Prix & rentabilité

**Toujours** calculer avec `ecomkit price` (jamais de calcul mental).

```bash
# Prix conseillé pour 20 % de marge contributive
ecomkit price --achat 58 --devise-taux 0.128 --transport 4.5 --hors-ue --taux-douane 0.027 \
  --paiement-pct 0.015 --paiement-fixe 0.25 --pub 6 --taux-retour 0.04 --cout-retour 12 --cible-mc 0.20 \
  --concurrents 24.9,27.5,29.9
# Évaluer un prix imposé
ecomkit price --achat 8.5 --transport 1.2 --pv-ttc 24.90
```
Sortie : achat HT €, transport, droits, prix de revient, PV TTC/HT, TVA, marge brute, **taux de marge (sur coût)**, **taux de marque (sur PV HT)**, coefficient, frais de paiement, pub, provision retours, marge contributive, bénéfice/commande, ROAS seuil TTC et HT, alertes.

## Paramètres à sourcer
- Devise : taux BCE du jour (MCP Sendcloud `exchange-rates` ou https://www.ecb.europa.eu) ; ajouter 2-3 % de marge de change si paiement différé.
- Douane : code SH/TARIC exact ; MCP Sendcloud `duties-and-taxes` peut estimer droits + taxes par envoi.
- TVA : 20 % standard ; 5,5 % la plupart des denrées alimentaires ; 10 % certains cas. **epicerie-saintbrieuc.fr a le calcul de taxes WooCommerce désactivé** : saisir des prix TTC, et vérifier avec l'expert-comptable le régime réel (franchise en base `--franchise-tva` ou TVA incluse).
- Paiement : Stripe UE ≈ 1,5 % + 0,25 € (cartes standard UE ; vérifier le contrat).
- Pub : CPA historique réel (Meta/Google) sinon hypothèse affichée comme telle.
- Retours : taux réel de la catégorie si disponible.

## Stratégie
Prix concurrentiel = position vs médiane ; ne jamais descendre sous le prix assurant marge contributive > 0. Remises par quantité : recalculer chaque palier. Promo : le prix barré doit être le prix le plus bas pratiqué dans les 30 jours (Code de la consommation L112-1-1).
