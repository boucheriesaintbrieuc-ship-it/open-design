# Accès et clés manquants (rapport unique, 2026-12-02)

Priorité : **P1** bloque une fonction centrale ; **P2** améliore la qualité ; **P3** est optionnel. Aucun abonnement n'a été souscrit.

## Déjà opérationnel (aucune action)

| Accès | Via | Vérifié |
|---|---|---|
| O'Market — epicerie-saintbrieuc.fr (WooCommerce 11.3.1, WP 7.1.5, Yoast 29) | connecteur claude.ai `Epicerie_Saint_Brieuc_WordPress` (création produits, variations, médias, SEO Yoast, aperçu) | oui, catégories et attributs lus |
| hover-store.fr (WooCommerce, API wc/v3) | connecteur `Hover_Store` : recherche, lecture, modification de produits, **pas de création** | oui, connexion OK |
| Navigation / pages JS | MCP Playwright (installé, gratuit) | connecté |
| Lecture de pages | MCP Fetch (installé, gratuit) | connecté |
| Recherche web | WebSearch intégré ; TinyFish (connecteur, crédits) | — |
| Douanes, taux de change, transport | connecteur Sendcloud (`duties-and-taxes`, `exchange-rates`) | outils présents |
| Génération / détourage / upscaling d'images | connecteurs higgsfield, ElevenLabs (crédits, accord requis par génération) | outils présents |
| Google Drive / Sheets | connecteurs claude.ai | outils présents |

## À fournir

| P | Accès | Pourquoi | Comment l'obtenir | Coût |
|---|---|---|---|---|
| P1 | **Clé REST WooCommerce hover-store.fr** (`WOO_URL`, `WOO_KEY`, `WOO_SECRET`) | le connecteur Hover_Store ne crée pas de produits | WP Admin → WooCommerce → Réglages → Avancé → API REST → Ajouter une clé, droits Lecture/Écriture, utilisateur « Shop manager » | gratuit |
| P1 | **Ré-authentifier Shopify** | le connecteur est déconnecté (session expirée) | `/mcp` dans Claude Code, ou Réglages claude.ai → Connecteurs | — |
| P1 | **Machine locale** | ce conteneur cloud est éphémère ; `install.sh` doit tourner sur ton ordinateur pour que le système soit permanent | voir « Actions » ci-dessous | — |
| P2 | `TAVILY_API_KEY` | recherche web multilingue par API | tavily.com | offre gratuite ~1 000 req/mois |
| P2 | `FIRECRAWL_API_KEY` | crawl de catalogues fournisseurs complets | firecrawl.dev | offre gratuite limitée |
| P2 | `ALIEXPRESS_APP_KEY/SECRET` | données AliExpress légitimes (pas de scraping) | portals.aliexpress.com (Open Platform, Dropshipping/Affiliate) | gratuit |
| P2 | `CJ_API_KEY` | catalogue, stock et prix CJdropshipping, entrepôts UE | compte CJ → API | gratuit |
| P2 | Ahrefs (connecteur) ou `DATAFORSEO_*` | volumes de mots-clés réels | Ahrefs : autoriser le connecteur claude.ai (abonnement Ahrefs requis) ; DataForSEO : paiement à l'usage | payant |
| P2 | Google Search Console / GA4 d'O'Market | mots-clés déjà positionnés, anti-cannibalisation | l'extension Easy MCP AI les expose : activer ces outils dans WP Admin → Easy MCP AI → Tools | gratuit |
| P3 | Google Merchant Center | diagnostic du flux Shopping | Merchant API + compte de service Google Cloud (aucun MCP officiel maintenu) | gratuit |
| P3 | `APIFY_TOKEN` / `BRIGHTDATA_API_TOKEN` | marketplaces (Amazon, Temu, 1688…) par des acteurs sous licence | apify.com / brightdata.com | crédit gratuit puis payant |
| P3 | `BIGBUY_API_KEY`, flux vidaXL | synchronisation stock UE | abonnement BigBuy ; programme dropshipping vidaXL | payant / sur candidature |
| P3 | Comptes revendeur Faire / Ankorstore | marques européennes en gros | candidature revendeur | gratuit |
| P3 | Semrush, Browserbase, Cloudinary, Exa, Brave | redondants avec ce qui précède | — | payant/optionnel |
| — | PrestaShop / Magento | aucune boutique de ce type détectée ; connecteurs prêts (`PS_URL`/`PS_KEY`) | — | — |

## Points à trancher par toi ou ton comptable (constatés, non modifiés)

1. **TVA sur O'Market** : le calcul des taxes WooCommerce est **désactivé** (`woocommerce_calc_taxes = no`). Les prix sont donc saisis tels qu'affichés. Pour un régime réel de TVA (5,5 % sur la plupart des denrées alimentaires, 20 % sur le bazar), les marges calculées en TTC sont fausses tant que le taux par produit n'est pas défini. Indique le régime réel (`--tva 0.055` / `--tva 0.20`, ou `--franchise-tva`).
2. **Promotions permanentes** : plusieurs produits affichent un prix barré à 19,99 € pour un prix de vente de 9,99 €. Un prix barré doit correspondre au prix le plus bas pratiqué dans les 30 jours précédant la promotion (art. L112-1-1 du Code de la consommation). Risque DGCCRF si le 19,99 € n'a jamais été pratiqué.
3. **SKU vides** sur au moins 7 produits (catégorie Théières). La détection de doublons par SKU ne fonctionne pas : l'agent bascule sur la similarité de nom. Recommandé : attribuer des SKU.
4. **Hover Store / hoverboards** : la famille `mobilite_electrique` exige la norme EN 17128, la capacité de batterie en Wh, une notice FR et la vitesse maximale. Les fiches existantes n'ont pas été auditées dans cette session ; lancer `/check-products hover-store` pour le faire.
