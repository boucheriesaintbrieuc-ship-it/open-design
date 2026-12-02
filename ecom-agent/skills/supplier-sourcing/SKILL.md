---
name: supplier-sourcing
description: Recherche et évaluation de fournisseurs - global supplier sourcing, grossistes (wholesale, français, européens, internationaux), fabricants et usines (factory direct), Chine (Alibaba, AliExpress, 1688, Taobao, Tmall, JD, DHgate, Made-in-China, Global Sources), Europe (BigBuy, vidaXL, Syncee, Spocket, Faire, Ankorstore, Europages), dropshipping (CJdropshipping…), private/white label, fiabilité fournisseur, négociation de prix, contacts, MOQ, extraction de catalogue fournisseur, comparaison transport et délais, coût rendu (landed cost), droits de douane. Utiliser pour /find-supplier, /find-manufacturer, /find-wholesaler, /china-sourcing, /europe-sourcing.
---

# Sourcing fournisseurs

## Carte des sources et mode d'accès autorisé
| Source | Accès | Remarque |
|---|---|---|
| Alibaba.com | Recherche web, page publique, Alibaba Open Platform (compte vendeur) | Vérifier « Verified Supplier », années, Trade Assurance |
| 1688.com / Taobao / Tmall | Recherche web en chinois ; consultation nécessite souvent compte → agent d'achat (Superbuy, CSSBuy…) ou Apify/Bright Data sous licence | Prix intérieurs CN HT, sans export |
| AliExpress | AliExpress Open Platform (Affiliate/Dropshipping API, clé gratuite) | Pas de scraping |
| CJdropshipping | API officielle (clé gratuite) | Stocks entrepôts UE |
| DHgate / Made-in-China / Global Sources | Pages publiques, formulaires contact | |
| BigBuy | API (abonnement payant) | Stock ES, flux CSV/API |
| vidaXL / dropshippingXL | Flux CSV/XML partenaires | |
| Syncee / Spocket | Apps Shopify/Woo (payantes) | |
| Faire / Ankorstore | Comptes revendeur (B2B, gratuits sur candidature) | Marques européennes |
| Europages / Kompass / SoloStocks / Merkandi | Annuaires publics | |
| Sites de marques | Formulaire « devenir revendeur » | Autorisation de revente = sécurise la marque |

## Méthode
1. Remonter au **fabricant** : marquage produit, déclaration CE (nom + adresse), brevets, salons (Canton Fair, Ambiente), Europages.
2. Lister ≥3 fournisseurs par zone pertinente (CN, UE, FR) avec : prix unitaire HT par palier, MOQ, Incoterm, délai production, transport (express/aérien/mer/rail/stock UE), dropshipping oui/non, échantillon, paiement.
3. **Coût rendu** : `ecomkit price --achat X --devise-taux T --transport Y --hors-ue --taux-douane D` (taux TARIC réel : https://ec.europa.eu/taxation_customs/dds2/taric). Petits colis B2C < 150 € : IOSS ; la suppression de la franchise de droits UE pour les petits colis est en cours de mise en œuvre (forfait par article annoncé à partir de 2026 — **vérifier le régime en vigueur à la date** ; confiance moyenne).
4. **Fiabilité** /100 : ancienneté 15 · vérification tierce/audit 20 · avis/litiges 20 · réactivité 10 · conformité documentaire (CE/DoC/tests) 25 · transparence prix 10. Signaux rouges : prix < 50 % du marché sur une marque, refus de facture, paiement Western Union, pas d'adresse.
5. **Négociation** : rédiger le message (fr/en/zh) — demandes : paliers, échantillon, documents (DoC, rapports de test, MSDS batterie), étiquetage FR, emballage neutre. **Ne pas envoyer** ni commander sans accord explicite.
6. Catalogue fournisseur : flux CSV/XML/Excel/PDF → skill web-extraction → normalisation listing.json.

## Livrable
Tableau comparatif trié par coût rendu + score de fiabilité + recommandation motivée + alternatives. Chaque ligne : URL + date de consultation.
