---
name: compliance-qc
description: Conformité et contrôle qualité - conformité produit européenne, GPSR (règlement 2023/988), marquage CE, sécurité produit, étiquetage, INCO alimentaire, cosmétiques, jouets, batteries, vérification de marque déposée, détection de contrefaçon, propriété intellectuelle, conformité légale e-commerce, validation des données, liens cassés, validation des images, audit de fiche, doublons, contrôle qualité catalogue. Utiliser pour /check-products et l'étape 16 ; bloque la publication en cas de manque.
---

# Conformité & contrôle qualité

`ecomkit validate listing.json` → `publiable`, `score`, `bloquants`, `avertissements`. Exit 2 = publication interdite.

## Familles (compliance.family)
| Famille | Textes | Exigences vérifiées |
|---|---|---|
| general | GPSR (UE) 2023/988 art. 19 | fabricant (nom, adresse, contact), personne responsable UE si fabricant hors UE, identifiant produit, avertissements/consignes FR |
| electrique | + 2014/35, 2014/30, RoHS, DEEE | marquage CE, DoC UE, tension/puissance, éco-participation si producteur |
| mobilite_electrique | + EN 17128, règlement batteries 2023/1542 | norme, Wh, notice FR, vitesse max ; transport lithium UN38.3 |
| jouet | 2009/48/CE (nouveau règlement en transition) | CE, âge, avertissements visibles avant achat |
| cosmetique | (CE) 1223/2009 | INCI, personne responsable UE, contenance, PAO/DDM, CPNP |
| alimentaire | INCO (UE) 1169/2011 | dénomination, ingrédients, allergènes mis en évidence, quantité nette, conservation, exploitant, nutrition ; origine si exigée |

## Vérifications externes
- Rappels : Safety Gate (https://ec.europa.eu/safety-gate-alerts), RappelConso (https://rappel.conso.gouv.fr, API data.economie.gouv.fr).
- Marques : EUIPO eSearch / INPI ; revente de marque = approvisionnement légitime prouvé (facture distributeur agréé) ; « compatible avec X » autorisé seulement si nécessaire et non trompeur.
- Contrefaçon : prix anormalement bas, logo approximatif, vendeur sans autorisation → bloquer.
- Liens : statut HTTP des URLs d'images et liens internes.
- E-commerce FR : prix TTC affiché, frais de port avant commande, délai de livraison, droit de rétractation 14 j, garantie légale de conformité 2 ans, prix de référence promos.

Le contrôle porte sur la présence des informations, pas sur leur exactitude : en cas de doute sur une catégorie réglementée, recommander la vérification par un professionnel.
