import random
import shutil
import sys
from pathlib import Path

import yaml
from ultralytics.data.utils import check_det_dataset

src, names = Path(sys.argv[1]), sys.argv[2:]
out = Path("datasets/final") / src.name
shutil.rmtree(out, ignore_errors=True)

images = sorted(p for p in src.rglob("*") if p.suffix.lower() in {".jpg", ".jpeg", ".png", ".bmp", ".webp"})
random.Random(42).shuffle(images)
a, b = int(len(images) * 0.8), int(len(images) * 0.9)

for split, items in {"train": images[:a], "val": images[a:b], "test": images[b:]}.items():
    (out / "images" / split).mkdir(parents=True)
    (out / "labels" / split).mkdir(parents=True)
    for n, img in enumerate(items):
        lab = Path(*["labels" if p == "images" else p for p in img.parts]).with_suffix(".txt")
        shutil.copy2(img, out / "images" / split / f"{n}_{img.name}")
        shutil.copy2(lab, out / "labels" / split / f"{n}_{img.stem}.txt")
    print(split, len(items))

config = {"path": out.resolve().as_posix(), "train": "images/train", "val": "images/val",
          "test": "images/test", "names": dict(enumerate(names))}
(out / "data.yaml").write_text(yaml.safe_dump(config, sort_keys=False))
check_det_dataset(str(out / "data.yaml"))
print("data.yaml is valid:", out / "data.yaml")
