import sys
from collections import Counter
from pathlib import Path

root = Path(sys.argv[1])
images = [p for p in root.rglob("*") if p.suffix.lower() in {".jpg", ".jpeg", ".png", ".bmp", ".webp"}]
classes, problems = Counter(), []

for img in images:
    parts = list(img.parts)
    for i in range(len(parts) - 2, -1, -1):
        if parts[i] == "images":
            parts[i] = "labels"
            break
    label = Path(*parts).with_suffix(".txt")
    if not label.exists():
        problems.append(f"missing label: {img}")
        continue
    for n, line in enumerate(label.read_text().splitlines(), 1):
        if not line.strip():
            continue
        try:
            c, x, y, w, h = line.split()
            c, x, y, w, h = int(c), float(x), float(y), float(w), float(h)
            assert c >= 0 and 0 < w <= 1 and 0 < h <= 1
            assert x - w / 2 >= -0.001 and x + w / 2 <= 1.001
            assert y - h / 2 >= -0.001 and y + h / 2 <= 1.001
            classes[c] += 1
        except (ValueError, AssertionError):
            problems.append(f"bad box: {label} line {n}")

report = [f"images: {len(images)}", f"boxes per class id: {dict(classes)}",
          f"problems: {len(problems)}"] + problems
(root / "report.txt").write_text("\n".join(report), encoding="utf-8")
print("\n".join(report[:13]))
