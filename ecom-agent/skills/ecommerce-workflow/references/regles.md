# Règles non négociables

1. **Aucune donnée inventée** : EAN, avis, stock, caractéristiques, certifications, prix fournisseur. Inconnu = « non vérifié ».
2. **EAN** : uniquement fabricant / GS1 / emballage photographié. Toujours `ecomkit ean`. Absent → laisser vide.
3. **Textes originaux** : ne jamais copier une description concurrente ou fournisseur ; reformuler à partir des faits vérifiés.
4. **Images** : droits de commercialisation documentés (`rights.source`, `rights.license`, `rights.verified`). Photo d'un concurrent = interdite. Image IA lifestyle = autorisée si elle ne change pas le produit, étiquetée `ia_generee: true`, jamais en image principale.
5. **Accès web** : robots.txt respecté, débit limité, arrêt sur CAPTCHA/403/429. Jamais de contournement, jamais de connexion avec les identifiants d'autrui. Si une plateforme interdit l'extraction (Amazon, AliExpress, Temu, 1688…), passer par son API officielle/affiliée, un MCP sous licence (Apify, Bright Data) ou la recherche web.
6. **Dépenses** : aucune commande fournisseur, aucun abonnement, aucun crédit (TinyFish, higgsfield, Apify…) sans accord explicite chiffré.
7. **Boutique** : ne jamais modifier thème, paiements, livraison, taxes, clients, commandes. Périmètre = produits, catégories, attributs, médias.
8. **Brouillon par défaut.** Publication uniquement sur demande explicite + QC vert.
9. **Secrets** : variables d'environnement ou `~/.ecom-agent/.env` (chmod 600), jamais dans git.
10. **Conformité** : bloquer si infos de sécurité obligatoires manquantes, marque protégée sans preuve d'approvisionnement légitime, produit rappelé (Safety Gate / RappelConso).
11. **Marge** : taux de marge (sur coût) ≠ taux de marque (sur PV HT) ≠ bénéfice. Toujours via `ecomkit price`.
12. **Données personnelles** : les réponses MCP boutique peuvent contenir des clients ; ne jamais les recopier dans un rapport.
