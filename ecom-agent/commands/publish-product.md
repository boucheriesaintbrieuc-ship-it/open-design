---
description: Publier un produit validé
argument-hint: <ID produit | listing.json> [boutique]
---

Demande : $ARGUMENTS

Suis la ou les compétences : ecommerce-integration, compliance-qc.
Revalide (ecomkit validate + contrôle rendu) ; si vert, passe le statut à publié. L'invocation de cette commande vaut demande explicite de publication pour les produits nommés.

Respecte ~/.claude/skills/ecommerce-workflow/references/regles.md. Termine par un rapport en français : résultats sourcés, « Non vérifié », coûts engagés (aucun sans accord), prochaine action proposée.
