import shutil
import sys
from pathlib import Path

import yaml

src = Path(sys.argv[1])
want = [a.lower() for a in sys.argv[2:]]
out = Path("datasets/clean") / "_".join(want) / src.name
names = yaml.safe_load((src / "data.yaml").read_text(encoding="utf-8"))["names"]
names = names if isinstance(names, dict) else dict(enumerate(names))
ids = {str(i): str(want.index(str(n).lower())) for i, n in names.items() if str(n).lower() in want}

count = 0
for img in src.rglob("*"):
    if img.suffix.lower() not in {".jpg", ".jpeg", ".png", ".bmp", ".webp"}:
        continue
    rel = img.relative_to(src)
    lab = Path(*["labels" if p == "images" else p for p in rel.parts]).with_suffix(".txt")
    if not (src / lab).exists():
        continue
    rows = [r.split() for r in (src / lab).read_text().splitlines()]
    keep = [" ".join([ids[r[0]]] + r[1:]) for r in rows if len(r) == 5 and r[0] in ids]
    if keep:
        (out / rel).parent.mkdir(parents=True, exist_ok=True)
        (out / lab).parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(img, out / rel)
        (out / lab).write_text("\n".join(keep) + "\n")
        count += 1
print("Classes kept:", want, "| images:", count)
