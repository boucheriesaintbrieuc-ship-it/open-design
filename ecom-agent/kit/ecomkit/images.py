"""Pipeline packshot : contrôle qualité, recadrage carré centré sur fond blanc,
WebP/AVIF, nommage SEO, déduplication perceptuelle.

Ne modifie jamais le produit lui-même : uniquement cadrage, fond (si déjà
uni ou détouré), taille et compression. Le détourage IA d'un fond complexe
passe par un outil externe (rembg / MCP higgsfield remove_background) puis
validation visuelle humaine.
"""
from __future__ import annotations

import json
from pathlib import Path

from PIL import Image, ImageChops, ImageFilter, ImageOps, ImageStat

from .slug import slugify

MIN_ZOOM = 1000      # px côté, en dessous pas de zoom correct
TARGET = 1600        # px côté sortie


def _flatten(im: Image.Image, bg=(255, 255, 255)) -> Image.Image:
    im = ImageOps.exif_transpose(im)
    if im.mode in ("RGBA", "LA") or (im.mode == "P" and "transparency" in im.info):
        im = im.convert("RGBA")
        base = Image.new("RGB", im.size, bg)
        base.paste(im, mask=im.split()[-1])
        return base
    return im.convert("RGB")


def bbox_product(im: Image.Image, tol: int = 18) -> tuple | None:
    """Boîte englobante du sujet par différence avec la couleur des coins."""
    corners = [im.getpixel(p) for p in [(0, 0), (im.width - 1, 0), (0, im.height - 1), (im.width - 1, im.height - 1)]]
    bg = tuple(sum(c[i] for c in corners) // 4 for i in range(3))
    diff = ImageChops.difference(im, Image.new("RGB", im.size, bg)).convert("L")
    diff = diff.point(lambda v: 255 if v > tol else 0)
    return diff.getbbox()


def background_is_uniform(im: Image.Image, tol: int = 12) -> bool:
    w, h = im.size
    b = max(2, min(w, h) // 50)
    strips = [im.crop((0, 0, w, b)), im.crop((0, h - b, w, h)), im.crop((0, 0, b, h)), im.crop((w - b, 0, w, h))]
    return all(max(ImageStat.Stat(s).stddev) < tol for s in strips)


def sharpness(im: Image.Image) -> float:
    g = im.convert("L")
    if max(g.size) > 1000:
        g = g.resize((g.width * 1000 // max(g.size), g.height * 1000 // max(g.size)))
    return round(ImageStat.Stat(g.filter(ImageFilter.FIND_EDGES)).var[0], 1)


def dhash(im: Image.Image, size: int = 8) -> str:
    g = im.convert("L").resize((size + 1, size), Image.LANCZOS)
    px = list(g.tobytes())
    bits = "".join("1" if px[r * (size + 1) + c] > px[r * (size + 1) + c + 1] else "0" for r in range(size) for c in range(size))
    return f"{int(bits, 2):016x}"


def hamming(a: str, b: str) -> int:
    return bin(int(a, 16) ^ int(b, 16)).count("1")


def quality_check(path: str) -> dict:
    im = _flatten(Image.open(path))
    w, h = im.size
    issues = []
    if min(w, h) < MIN_ZOOM:
        issues.append(f"résolution {w}x{h} < {MIN_ZOOM}px : zoom dégradé")
    if min(w, h) < 500:
        issues.append("BLOQUANT : image trop petite (<500px)")
    s = sharpness(im)
    if s < 40:
        issues.append(f"netteté faible ({s}) : flou probable")
    uni = background_is_uniform(im)
    return {"path": path, "width": w, "height": h, "ratio": round(w / h, 3), "sharpness": s,
            "fond_uni": uni, "dhash": dhash(im), "issues": issues}


def packshot(path: str, out_dir: str, name: str, index: int = 1, margin: float = 0.08,
             size: int = TARGET, formats=("webp", "avif", "jpg"), force_bg: bool = False) -> dict:
    """Carré 1:1, produit centré avec marge, fond blanc. Refuse un fond non uni
    (risque de laisser un décor) sauf force_bg=True après détourage validé."""
    src = Image.open(path)
    im = _flatten(src)
    if not background_is_uniform(im) and not force_bg:
        return {"path": path, "ok": False,
                "reason": "fond non uni : détourer d'abord (rembg/higgsfield), vérifier visuellement, puis relancer avec --force-bg"}
    box = bbox_product(im) or (0, 0, im.width, im.height)
    subj = im.crop(box)
    side_inner = int(size * (1 - 2 * margin))
    scale = side_inner / max(subj.size)
    upscale = scale > 1
    if scale > 2:
        scale = 2.0   # au-delà, on fabrique des détails : interdit
    subj = subj.resize((max(1, round(subj.width * scale)), max(1, round(subj.height * scale))), Image.LANCZOS)
    canvas = Image.new("RGB", (size, size), (255, 255, 255))
    canvas.paste(subj, ((size - subj.width) // 2, (size - subj.height) // 2))
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    base = f"{slugify(name, 8)}-{index}"
    written = {}
    for fmt in formats:
        p = out / f"{base}.{fmt}"
        if fmt == "webp":
            canvas.save(p, "WEBP", quality=85, method=6)
        elif fmt == "avif":
            canvas.save(p, "AVIF", quality=60)
        else:
            canvas.save(p, "JPEG", quality=86, optimize=True, progressive=True)
        written[fmt] = {"path": str(p), "ko": round(p.stat().st_size / 1024, 1)}
    warn = []
    if upscale:
        warn.append(f"agrandissement x{scale:.2f} : source sous-dimensionnée, chercher une image officielle plus grande")
    return {"path": path, "ok": True, "outputs": written, "size": size, "warnings": warn}


def dedupe(paths: list[str], threshold: int = 6) -> list[list[str]]:
    hashes = [(p, dhash(_flatten(Image.open(p)))) for p in paths]
    groups, used = [], set()
    for i, (p, h) in enumerate(hashes):
        if p in used:
            continue
        g = [p] + [q for q, k in hashes[i + 1:] if q not in used and hamming(h, k) <= threshold]
        used.update(g)
        if len(g) > 1:
            groups.append(g)
    return groups


if __name__ == "__main__":
    import sys
    print(json.dumps(quality_check(sys.argv[1]), ensure_ascii=False, indent=2))
