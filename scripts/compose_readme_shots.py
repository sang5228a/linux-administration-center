#!/usr/bin/env python3
"""Compose the README images hero, themes and workflow from plain LAC screenshots.

usage: python3 scripts/compose_readme_shots.py INDIR OUTDIR [hero] [themes] [workflow] [--format png|webp] [--drawer-x N]

INDIR holds the PNGs made by the other scripts (1440x900 each):
  hero      dashboard-ko-light-1440.png + dashboard-en-dark-1440.png   (scripts/screenshots.py)
  themes    users-ko-light-1440.png + users-en-dark-1440.png           (scripts/screenshots.py)
  workflow  e2e-chmod-preview.png, e2e-chmod-result.png, e2e-zip-result.png   (scripts/e2e_ui.py)
Output sizes and layout match docs/screenshots/{hero,themes,workflow}.webp: hero 1600x860, themes 1440x900,
workflow 1800x960. --format webp writes quality 82 (method 6); default is PNG.
--drawer-x sets the left edge of the result drawer in the e2e shots (default: detected, fallback 840).

Dev-only dependency: Pillow with WebP and FreeType (e.g. Ubuntu's python3-pil, or `pip install pillow`).
It is deliberately NOT in requirements.txt. Text uses the bundled Pretendard font from lac/static/vendor/fonts.
"""
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parent.parent
FONT = ROOT / "lac/static/vendor/fonts/PretendardVariable.woff2"
ACCENT = (61, 191, 139)
SS = 4  # supersampling for anti-aliased shapes

WORKFLOW_STEPS = [
    ("e2e-chmod-preview.png", "실행 전 미리보기", "실행할 명령과 검증 명령을 먼저 확인"),
    ("e2e-chmod-result.png", "실제 실행 결과", "실행된 명령 · 종료 코드 · 감사 번호"),
    ("e2e-zip-result.png", "시스템에서 재검증", "Python API 호출도 그대로 표시"),
]


def font(size, weight):
    f = ImageFont.truetype(str(FONT), size)
    f.set_variation_by_name(weight)
    return f


def rounded_mask(size, radius):
    w, h = size
    m = Image.new("L", (w * SS, h * SS), 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, w * SS - 1, h * SS - 1), radius * SS, fill=255)
    return m.resize(size, Image.LANCZOS)


def bilinear(size, tl, tr, bl, br):
    """Four-corner gradient."""
    w, h = size
    mx = Image.linear_gradient("L").rotate(90, expand=True).resize(size)  # 0 at the left, 255 at the right
    my = Image.linear_gradient("L").resize(size)
    top = Image.composite(Image.new("RGB", size, tr), Image.new("RGB", size, tl), mx)
    bottom = Image.composite(Image.new("RGB", size, br), Image.new("RGB", size, bl), mx)
    return Image.composite(bottom, top, my)


def paste_window(canvas, shot, box, radius, shadow=True, outline=(255, 255, 255, 40)):
    """Paste shot resized into box=(x, y, w, h) with rounded corners, a soft shadow and a 1px outline."""
    x, y, w, h = box
    if shadow:
        sh = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
        ImageDraw.Draw(sh).rounded_rectangle((x, y + 14, x + w, y + h + 14), radius, fill=(0, 0, 0, 150))
        canvas.alpha_composite(sh.filter(ImageFilter.GaussianBlur(22)))
    img = shot.convert("RGB")
    if img.size != (w, h):
        img = img.resize((w, h), Image.LANCZOS)
    canvas.paste(img, (x, y), rounded_mask((w, h), radius))
    if outline:
        ol = Image.new("RGBA", (w * SS, h * SS), (0, 0, 0, 0))
        ImageDraw.Draw(ol).rounded_rectangle((0, 0, w * SS - 1, h * SS - 1), radius * SS, outline=outline, width=SS)
        canvas.alpha_composite(ol.resize((w, h), Image.LANCZOS), (x, y))


def hero(indir):
    W, H = 1600, 860
    base = Image.new("RGB", (W, H), (6, 16, 13))
    # green glow from the top left: an ellipse centred at (220, 0), strongest in the centre
    rx, ry = 1100, 520
    dist = Image.radial_gradient("L").resize((2 * rx, 2 * ry))  # 0 = centre, 179 = ellipse edge, 255 = corner
    falloff = dist.point(lambda v: int(255 * max(0.0, 1 - v / 179) ** 1.5))
    mask = Image.new("L", (W, H), 0)
    mask.paste(falloff, (220 - rx, -ry))
    canvas = Image.composite(Image.new("RGB", (W, H), (30, 110, 76)), base, mask).convert("RGBA")
    grid = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    g = ImageDraw.Draw(grid)
    for x in range(0, W, 40):
        g.line((x, 0, x, H), fill=(255, 255, 255, 9))
    for y in range(0, H, 40):
        g.line((0, y, W, y), fill=(255, 255, 255, 9))
    canvas.alpha_composite(grid)
    paste_window(canvas, Image.open(indir / "dashboard-ko-light-1440.png"), (60, 70, 1000, 625), 14)
    paste_window(canvas, Image.open(indir / "dashboard-en-dark-1440.png"), (540, 230, 1000, 625), 14)
    return canvas.convert("RGB")


def themes(indir):
    W, H = 1440, 900
    light = Image.open(indir / "users-ko-light-1440.png").convert("RGB").resize((W, H))
    dark = Image.open(indir / "users-en-dark-1440.png").convert("RGB").resize((W, H))
    top, bottom = 892, 547  # x of the split line at y=0 and y=H
    m = Image.new("L", (W * SS, H * SS), 0)
    ImageDraw.Draw(m).polygon([(0, 0), (top * SS, 0), (bottom * SS, H * SS), (0, H * SS)], fill=255)
    out = Image.composite(light, dark, m.resize((W, H), Image.LANCZOS)).convert("RGBA")
    ln = Image.new("RGBA", (W * SS, H * SS), (0, 0, 0, 0))
    ImageDraw.Draw(ln).line((top * SS, -SS * 4, bottom * SS, (H + 4) * SS), fill=ACCENT + (255,), width=4 * SS)
    out.alpha_composite(ln.resize((W, H), Image.LANCZOS))
    return out.convert("RGB")


def drawer_left(img, override):
    """Left edge of the right-hand result drawer: first big brightness jump on the middle row."""
    if override is not None:
        return override
    g = img.convert("L")
    y = g.height // 2
    for x in range(g.width // 2, g.width - 100):
        if abs(g.getpixel((x, y)) - g.getpixel((x - 1, y))) > 60:
            return x
    return 840


def workflow(indir, drawer_x=None):
    W, H = 1800, 960
    canvas = bilinear((W, H), (14, 58, 41), (12, 42, 29), (9, 33, 24), (6, 16, 13)).convert("RGBA")
    d = ImageDraw.Draw(canvas)
    f_num, f_title, f_sub, f_arrow = font(22, "SemiBold"), font(28, "Bold"), font(17, "Regular"), font(34, "Bold")
    card_w, card_h, step = 544, 780, 580
    for i, (name, title, sub) in enumerate(WORKFLOW_STEPS):
        x0 = 48 + i * step
        # numbered badge
        badge = Image.new("RGBA", (46 * SS, 46 * SS), (0, 0, 0, 0))
        ImageDraw.Draw(badge).rounded_rectangle((0, 0, 46 * SS - 1, 46 * SS - 1), 10 * SS, fill=ACCENT + (255,))
        canvas.alpha_composite(badge.resize((46, 46), Image.LANCZOS), (x0, 46))
        d.text((x0 + 23, 69), str(i + 1), font=f_num, fill=(6, 30, 20), anchor="mm")
        # title and subtitle: glyph tops at y=45 and y=81, as in the original
        for text, f, top, colour in ((title, f_title, 45, (232, 255, 245)), (sub, f_sub, 81, (169, 215, 197))):
            t = d.textbbox((0, 0), text, font=f, anchor="ls")[1]
            d.text((x0 + 60, top - t), text, font=f, fill=colour, anchor="ls")
        # card: the drawer of the e2e screenshot at 1:1, left part only
        shot = Image.open(indir / name).convert("RGB")
        left = drawer_left(shot, drawer_x)
        crop = shot.crop((left, 0, left + card_w, card_h))
        paste_window(canvas, crop, (x0, 116, card_w, card_h), 16, outline=None)
        if i < len(WORKFLOW_STEPS) - 1:
            d.text((x0 + card_w + 18, 532), "›", font=f_arrow, fill=ACCENT, anchor="mm")
    return canvas.convert("RGB")


BUILDERS = {"hero": hero, "themes": themes, "workflow": workflow}


def main(argv):
    args, fmt, drawer_x = [], "png", None
    it = iter(argv)
    for a in it:
        if a == "--format":
            fmt = next(it)
        elif a == "--drawer-x":
            drawer_x = int(next(it))
        else:
            args.append(a)
    if len(args) < 2 or fmt not in ("png", "webp"):
        sys.exit(__doc__)
    indir, outdir = Path(args[0]), Path(args[1])
    names = args[2:] or list(BUILDERS)
    unknown = [n for n in names if n not in BUILDERS]
    if unknown:
        sys.exit(f"unknown image(s): {', '.join(unknown)}; choose from {', '.join(BUILDERS)}")
    outdir.mkdir(parents=True, exist_ok=True)
    failed = 0
    for n in names:
        try:
            img = workflow(indir, drawer_x) if n == "workflow" else BUILDERS[n](indir)
        except FileNotFoundError as e:
            print(f"SKIP {n}: missing input {Path(e.filename).name}")
            failed += 1
            continue
        out = outdir / f"{n}.{fmt}"
        if fmt == "webp":
            img.save(out, "WEBP", quality=82, method=6)
        else:
            img.save(out, optimize=True)
        print(f"{out}  {img.size[0]}x{img.size[1]}  {out.stat().st_size // 1024} KB")
    if failed:
        raise SystemExit(1)


if __name__ == "__main__":
    main(sys.argv[1:])
