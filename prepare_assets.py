"""把抠好的透明 PNG 统一裁边、缩放，输出为桌宠素材。"""
from pathlib import Path
from PIL import Image, ImageFilter

BASE = Path(__file__).parent
RAW = BASE / "assets_raw"
OUT = BASE / "assets"
OUT.mkdir(exist_ok=True)

TARGET_H = 420  # 统一高度，宽高比保留


def trim(im: Image.Image, pad: int = 6) -> Image.Image:
    bbox = im.getchannel("A").point(lambda a: 255 if a > 8 else 0).getbbox()
    if bbox:
        l, t, r, b = bbox
        l = max(0, l - pad); t = max(0, t - pad)
        r = min(im.width, r + pad); b = min(im.height, b + pad)
        im = im.crop((l, t, r, b))
    return im


def clean_white_edges(im: Image.Image) -> Image.Image:
    """去掉白底残留造成的浅色毛边：对半透明像素做轻微收缩 + 颜色拉向主体色。"""
    px = im.load()
    w, h = im.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a == 0:
                continue
            if a < 40:                      # 极淡的边缘直接丢掉
                px[x, y] = (r, g, b, 0)
            elif a < 200:                    # 半透明边缘：白边压暗，避免亮边
                k = 1 - a / 255.0
                px[x, y] = (int(r * (1 - 0.35 * k)), int(g * (1 - 0.35 * k)), int(b * (1 - 0.35 * k)), a)
    return im


def soften_watermark(im: Image.Image) -> Image.Image:
    """pose3 身上有淡淡的站点水印文字，用区域内中值滤波压掉（该区域是平滑渐变，几乎无副作用）。"""
    w, h = im.size
    box = (int(w * 0.22), int(h * 0.26), int(w * 0.78), int(h * 0.56))
    region = im.crop(box)
    body = region.convert("RGB").filter(ImageFilter.MedianFilter(size=5))
    body = body.filter(ImageFilter.MedianFilter(size=5))
    body = body.convert("RGBA")
    body.putalpha(region.getchannel("A"))
    # 边缘羽化后贴回，避免方块接缝
    mask = Image.new("L", region.size, 0)
    inner = Image.new("L", (max(1, region.width - 40), max(1, region.height - 40)), 255)
    mask.paste(inner, (20, 20))
    mask = mask.filter(ImageFilter.GaussianBlur(12))
    region.paste(body, (0, 0), mask)
    im.paste(region, box)
    return im


jobs = [("pose1_cut.png", "pose1.png", False),
        ("pose2_cut.png", "pose2.png", False),
        ("pose3_cut.png", "pose3.png", True)]

for src, dst, wm in jobs:
    im = Image.open(RAW / src).convert("RGBA")
    im = trim(im)
    if wm:
        im = soften_watermark(im)
    im = clean_white_edges(im)
    scale = TARGET_H / im.height
    im = im.resize((max(1, int(im.width * scale)), TARGET_H), Image.LANCZOS)
    im.save(OUT / dst)
    print(dst, im.size)

# 托盘 / exe 图标：用 pose1 做个 256 的 ico
icon_src = Image.open(OUT / "pose1.png")
canvas = Image.new("RGBA", (256, 256), (0, 0, 0, 0))
s = min(1.0, 236 / max(icon_src.size))
r = icon_src.resize((int(icon_src.width * s), int(icon_src.height * s)), Image.LANCZOS)
canvas.paste(r, ((256 - r.width) // 2, (256 - r.height) // 2), r)
canvas.save(BASE / "pet.ico", sizes=[(16, 16), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)])
canvas.save(OUT / "icon.png")
print("icon ok")
