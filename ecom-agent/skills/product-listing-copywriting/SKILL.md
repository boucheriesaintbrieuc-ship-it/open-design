---
name: product-listing-copywriting
description: Rédaction de fiches produits e-commerce en français - copywriting, descriptions courtes et longues, titre optimisé, bénéfices et caractéristiques, fiche technique, attributs, variantes, FAQ, tableau comparatif, catégorisation, tags, SKU, normalisation des données, traduction et listings multilingues, optimisation de conversion, cross-sell, up-sell, bundles. Utiliser pour /create-product et l'étape 11.
---

# Rédaction de fiche produit

## Entrée obligatoire
Faits vérifiés uniquement (carte d'identité + specs sourcées). Un fait absent n'est pas écrit.

## Structure produite (listing.json)
- **name** : `[Type] [Marque] [Modèle] [attribut clé] [variante]` ≤ 70 car., sans majuscules criardes.
- **short_description** : 2-3 phrases, bénéfice principal + usage + élément de réassurance réel (retrait magasin, délai réel).
- **long_description_html** (≥ 300 mots si la matière existe) :
  - `<h2>` bénéfice principal (contient le mot-clé principal)
  - `<h3>` 3-5 sections : usage, matériaux/fabrication, dimensions/contenance, entretien, compatibilités
  - tableau des caractéristiques `<table>` (valeurs + unités)
  - `<h2>Questions fréquentes</h2>` si pertinentes (issues des avis/concurrents, pas inventées)
- **specs** : clé/valeur normalisées (unités SI, virgule décimale FR).
- **tags**, **category_path** (catégories EXISTANTES du site d'abord), **SKU** : `[CAT3]-[MARQUE3]-[MODELE]-[VARIANTE]` en majuscules, unique (vérifier).
- **cross_sell / up_sell / bundles** : produits RÉELS du catalogue (chercher via MCP), avec justification.

## Style
Français naturel, phrases courtes, concret (chiffres, usages), vouvoiement, pas de superlatifs non prouvés (« meilleur », « n°1 », « garanti à vie » interdits sans preuve), pas d'allégations santé/environnement non autorisées (alimentaire : règlement 1924/2006 ; « écologique » : loi Climat interdit les allégations génériques). S'aligner sur le ton des fiches existantes du site (lire 3 fiches de la même catégorie avant d'écrire). Passer un contrôle anti-style IA (skill humanizer/unslop si disponible).

## Originalité
Ne reprendre aucune phrase d'une source. Contrôle : aucune séquence de 8 mots identique à une source consultée.

## Traduction
Traduire depuis la fiche FR validée ; adapter unités, normes, mots-clés locaux (refaire la recherche de mots-clés par langue).
