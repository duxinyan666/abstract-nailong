"""把新姿势的抠图结果处理成桌宠素材：裁边、缩放、底部淡出。"""
import urllib.request
from pathlib import Path

import numpy as np
from PIL import Image

BASE = Path(__file__).parent
RAW = BASE / "assets_raw"
OUT = BASE / "assets"
OUT.mkdir(exist_ok=True)

JOBS = [
    ("https://aka.doubaocdn.com/s/UnPRAQjEiV", "pose4"),   # 比心
    ("https://aka.doubaocdn.com/s/Y2dJ4QCKaU", "pose5"),   # 摊手
    ("https://aka.doubaocdn.com/s/EccHQUtbEW", "pose6"),   # 大笑
]
TARGET_H = 420


def fade_bottom(im: Image.Image, fade: int = 9) -> Image.Image:
    a = np.array(im.getchannel("A")).astype(np.float32)
    h = a.shape[0]
    for i in range(fade):
        a[h - 1 - i, :] *= (i + 1) / fade
    im.putalpha(Image.fromarray(a.clip(0, 255).astype("uint8")))
    return im


for url, name in JOBS:
    raw_path = RAW / f"{name}_cut.png"
    urllib.request.urlretrieve(url, raw_path)
    im = Image.open(raw_path).convert("RGBA")
    bbox = im.getchannel("A").point(lambda a: 255 if a > 8 else 0).getbbox()
    im = im.crop(bbox)
    s = TARGET_H / im.height
    im = im.resize((int(im.width * s), TARGET_H), Image.LANCZOS)
    im = fade_bottom(im)
    im.save(OUT / f"{name}.png")
    print(name, im.size)
