from pathlib import Path

from fastapi import APIRouter, HTTPException
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field

ROOT = Path("datasets").resolve()
TYPES = {".jpg", ".jpeg", ".png", ".bmp", ".webp"}
router = APIRouter(prefix="/api/annotate", tags=["annotate"])


class Box(BaseModel):
    c: int = Field(ge=0)
    x: float = Field(ge=0, le=1)
    y: float = Field(ge=0, le=1)
    w: float = Field(gt=0, le=1)
    h: float = Field(gt=0, le=1)


def image_path(path):
    p = (ROOT / path).resolve()
    if not p.is_relative_to(ROOT) or p.suffix.lower() not in TYPES or not p.exists():
        raise HTTPException(404)
    return p


def label_path(path):
    parts = list(image_path(path).relative_to(ROOT).parts)
    for i in range(len(parts) - 2, -1, -1):
        if parts[i] == "images":
            parts[i] = "labels"
            break
    return ROOT.joinpath(*parts).with_suffix(".txt")


@router.get("/images")
def images():
    return [p.relative_to(ROOT).as_posix() for p in sorted(ROOT.rglob("*")) if p.suffix.lower() in TYPES]


@router.get("/image")
def image(path: str):
    return FileResponse(image_path(path))


@router.get("/labels")
def load(path: str):
    f = label_path(path)
    rows = [r.split() for r in f.read_text().splitlines() if r.strip()] if f.exists() else []
    if any(len(r) != 5 for r in rows):
        raise HTTPException(400, "Not a box label file")
    return [dict(zip("cxywh", [int(r[0]), *map(float, r[1:])])) for r in rows]


@router.post("/labels")
def save(path: str, boxes: list[Box]):
    f = label_path(path)
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text("".join(f"{b.c} {b.x:.6f} {b.y:.6f} {b.w:.6f} {b.h:.6f}\n" for b in boxes))
    return {"saved": len(boxes)}
