"""Calcul de prix de revient, prix de vente et rentabilité.

Définitions (ne jamais les confondre) :
- Marge brute (€)      = PV HT - prix de revient complet
- Taux de marge (%)    = marge brute / prix de revient          (sur le coût)
- Taux de marque (%)   = marge brute / PV HT                    (sur le prix de vente)
- Coefficient          = PV TTC / prix de revient
- Marge contributive   = marge brute - frais de paiement - publicité - provision retours
- Bénéfice / commande  = marge contributive (avant frais fixes de structure)
- ROAS seuil (TTC)     = PV TTC / marge contributive avant publicité
"""
from __future__ import annotations

import math
from dataclasses import dataclass, asdict, field


@dataclass
class CostInput:
    achat_ht: float                    # prix d'achat unitaire HT, devise fournisseur
    devise_taux: float = 1.0           # 1 unité devise fournisseur = x EUR
    transport_ht: float = 0.0          # transport unitaire jusqu'au client/entrepôt (EUR)
    hors_ue: bool = False
    taux_douane: float = 0.0           # ex 0.037 ; s'applique à la valeur achat+transport
    droit_forfaitaire: float = 0.0     # forfait par article (petits colis), si applicable
    frais_dedouanement: float = 0.0
    emballage: float = 0.0
    tva: float = 0.20                  # taux de TVA de vente
    franchise_tva: bool = False        # franchise en base : pas de TVA collectée ni récupérée
    paiement_pct: float = 0.015        # commission en % du TTC encaissé (Stripe UE ~1,5 %)
    paiement_fixe: float = 0.25
    pub_par_commande: float = 0.0      # CPA publicitaire estimé (EUR)
    taux_retour: float = 0.0           # ex 0.05
    cout_par_retour: float = 0.0       # transport retour + perte (EUR)


@dataclass
class PriceResult:
    achat_ht_eur: float
    transport_ht: float
    droits_douane: float
    tva_import_non_recuperable: float
    prix_revient: float
    pv_ttc: float
    pv_ht: float
    tva_collectee: float
    marge_brute: float
    taux_marge: float
    taux_marque: float
    coefficient: float
    frais_paiement: float
    pub: float
    provision_retours: float
    marge_contributive: float
    taux_marge_contributive: float
    benefice_par_commande: float
    roas_seuil_ttc: float | None
    roas_seuil_ht: float | None
    alertes: list = field(default_factory=list)


def prix_revient(c: CostInput) -> dict:
    achat = c.achat_ht * c.devise_taux
    droits = 0.0
    tva_imp = 0.0
    if c.hors_ue:
        valeur = achat + c.transport_ht
        droits = valeur * c.taux_douane + c.droit_forfaitaire
        if c.franchise_tva:  # TVA import payée mais non récupérable
            tva_imp = (valeur + droits) * c.tva
    total = achat + c.transport_ht + droits + c.frais_dedouanement + c.emballage + tva_imp
    return {"achat": achat, "droits": droits, "tva_imp": tva_imp, "total": total}


def round_psy(x: float) -> float:
    """Arrondi commercial vers le haut en ,90 (ou ,99 sous 10 €)."""
    if x < 10:
        return math.floor(x) + 0.99 if x - math.floor(x) <= 0.99 else math.ceil(x) + 0.99
    base = math.floor(x)
    cand = base + 0.90
    return round(cand if cand >= x else base + 1.90, 2)


def evaluate(c: CostInput, pv_ttc: float) -> PriceResult:
    pr = prix_revient(c)
    rev = pr["total"]
    pv_ht = pv_ttc if c.franchise_tva else pv_ttc / (1 + c.tva)
    tva_coll = pv_ttc - pv_ht
    mb = pv_ht - rev
    frais_p = pv_ttc * c.paiement_pct + c.paiement_fixe
    prov = c.taux_retour * c.cout_par_retour
    mc_avant_pub = mb - frais_p - prov
    mc = mc_avant_pub - c.pub_par_commande
    alertes = []
    if mc <= 0:
        alertes.append("BLOQUANT : marge contributive négative ou nulle")
    if mb / pv_ht < 0.25 if pv_ht else True:
        alertes.append("taux de marque < 25 % : faible coussin pour promos et litiges")
    return PriceResult(
        achat_ht_eur=round(pr["achat"], 2), transport_ht=round(c.transport_ht, 2),
        droits_douane=round(pr["droits"], 2), tva_import_non_recuperable=round(pr["tva_imp"], 2),
        prix_revient=round(rev, 2), pv_ttc=round(pv_ttc, 2), pv_ht=round(pv_ht, 2),
        tva_collectee=round(tva_coll, 2), marge_brute=round(mb, 2),
        taux_marge=round(mb / rev, 4) if rev else 0.0,
        taux_marque=round(mb / pv_ht, 4) if pv_ht else 0.0,
        coefficient=round(pv_ttc / rev, 3) if rev else 0.0,
        frais_paiement=round(frais_p, 2), pub=round(c.pub_par_commande, 2),
        provision_retours=round(prov, 2), marge_contributive=round(mc, 2),
        taux_marge_contributive=round(mc / pv_ht, 4) if pv_ht else 0.0,
        benefice_par_commande=round(mc, 2),
        roas_seuil_ttc=round(pv_ttc / mc_avant_pub, 2) if mc_avant_pub > 0 else None,
        roas_seuil_ht=round(pv_ht / mc_avant_pub, 2) if mc_avant_pub > 0 else None,
        alertes=alertes,
    )


def price_for_target(c: CostInput, taux_mc_cible: float, arrondi: bool = True) -> PriceResult:
    """PV TTC tel que marge contributive / PV HT >= taux_mc_cible."""
    rev = prix_revient(c)["total"]
    k = 1.0 if c.franchise_tva else 1 + c.tva           # TTC = k * HT
    fixes = rev + c.paiement_fixe + c.pub_par_commande + c.taux_retour * c.cout_par_retour
    denom = 1 - c.paiement_pct * k - taux_mc_cible
    if denom <= 0:
        raise ValueError("cible de marge impossible avec ces commissions")
    pv_ht = fixes / denom
    pv_ttc = pv_ht * k
    return evaluate(c, round_psy(pv_ttc) if arrondi else pv_ttc)


def competitor_position(pv_ttc: float, concurrents: list[float]) -> dict:
    s = sorted(p for p in concurrents if p and p > 0)
    if not s:
        return {"n": 0}
    n = len(s)
    med = s[n // 2] if n % 2 else (s[n // 2 - 1] + s[n // 2]) / 2
    rang = sum(1 for p in s if p < pv_ttc)
    return {"n": n, "min": s[0], "mediane": round(med, 2), "max": s[-1],
            "ecart_vs_mediane_pct": round((pv_ttc / med - 1) * 100, 1),
            "concurrents_moins_chers": rang}


def as_dict(r: PriceResult) -> dict:
    return asdict(r)
