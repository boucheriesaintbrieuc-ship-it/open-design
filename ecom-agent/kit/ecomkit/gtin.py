"""Validation GTIN/EAN (8, 12, 13, 14). Ne génère JAMAIS de code : un EAN
s'achète auprès de GS1 ou provient du fabricant."""

def check_digit(body: str) -> int:
    total = 0
    for i, ch in enumerate(reversed(body)):
        total += int(ch) * (3 if i % 2 == 0 else 1)
    return (10 - total % 10) % 10


def validate(code: str) -> dict:
    c = (code or "").strip().replace(" ", "").replace("-", "")
    if not c.isdigit() or len(c) not in (8, 12, 13, 14):
        return {"code": code, "valid": False, "reason": "longueur ou caractères invalides"}
    ok = check_digit(c[:-1]) == int(c[-1])
    info = {"code": c, "valid": ok, "type": {8: "EAN-8", 12: "UPC-A", 13: "EAN-13", 14: "GTIN-14"}[len(c)]}
    if not ok:
        info["reason"] = "clé de contrôle incorrecte"
    elif len(c) == 13:
        p = c[:3]
        if p.startswith("2"):
            info["warning"] = "préfixe 2xx = usage interne/poids variable, pas un GTIN commercial"
        elif "300" <= p <= "379":
            info["gs1_prefix_country"] = "France/Monaco (préfixe d'attribution, pas l'origine du produit)"
    return info
