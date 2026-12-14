import hashlib
import sys
from collections import defaultdict
from pathlib import Path

groups = defaultdict(list)
for img in Path(sys.argv[1]).rglob("*"):
    if img.suffix.lower() in {".jpg", ".jpeg", ".png", ".bmp", ".webp"}:
        lab = Path(*["labels" if p == "images" else p for p in img.parts]).with_suffix(".txt")
        groups[hashlib.md5(img.read_bytes()).hexdigest()].append(lab)

differed = 0
for labs in groups.values():
    sets = [set(l.read_text().splitlines()) for l in labs if l.exists()]
    if len(sets) > 1:
        differed += any(s != sets[0] for s in sets)
        merged = "\n".join(sorted(set().union(*sets))) + "\n"
        for l in labs:
            l.write_text(merged)
print("Unique photos:", len(groups), "| copies with different labels:", differed)
