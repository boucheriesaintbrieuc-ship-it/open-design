---
description: Trouver les fournisseurs d'un produit
argument-hint: <produit>
---

Demande : $ARGUMENTS

Suis la ou les compétences : supplier-sourcing.
Lance en parallèle global-sourcing-agent, china-sourcing-agent, europe-sourcing-agent ; fusionne en un tableau trié par coût rendu (ecomkit price).

Respecte ~/.claude/skills/ecommerce-workflow/references/regles.md. Termine par un rapport en français : résultats sourcés, « Non vérifié », coûts engagés (aucun sans accord), prochaine action proposée.
