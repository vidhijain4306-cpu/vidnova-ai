import shutil
import sys
from pathlib import Path

import imagehash
import numpy as np
from PIL import Image


def label_of(img):
    parts = list(img.parts)
    for i in range(len(parts) - 2, -1, -1):
        if parts[i] == "images":
            parts[i] = "labels"
            break
    return Path(*parts).with_suffix(".txt")


def priority(p):
    split = 0 if "test" in p.parts else 1 if {"val", "valid"} & set(p.parts) else 2
    return (not label_of(p).exists(), split, str(p))


root = Path(sys.argv[1]).resolve()
apply = "--apply" in sys.argv
out = root.parent / (root.name + "_removed")
images = sorted((p for p in root.rglob("*") if p.suffix.lower() in {".jpg", ".jpeg", ".png", ".bmp", ".webp"}), key=priority)

hashes, kept, removed = [], [], []
for p in images:
    try:
        with Image.open(p) as im:
            h = imagehash.phash(im.convert("RGB")).hash.flatten()
    except Exception:
        removed.append((p, "corrupted"))
        continue
    if hashes and (np.array(hashes) != h).sum(axis=1).min() <= 4:
        removed.append((p, "duplicate"))
    else:
        hashes.append(h)
        kept.append(p)

kept_labels = {label_of(p) for p in kept}
for p, why in removed:
    print(why, p.relative_to(root))
    if apply:
        for f in (p, label_of(p)):
            if f.exists() and f not in kept_labels:
                dest = out / f.relative_to(root)
                dest.parent.mkdir(parents=True, exist_ok=True)
                shutil.move(str(f), str(dest))

print(f"Total {len(images)}, keep {len(kept)}, remove {len(removed)}, applied: {apply}")
