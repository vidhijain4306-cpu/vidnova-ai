from fastapi import APIRouter, Query

from app.providers.sources import PROVIDERS

router = APIRouter(prefix="/api/datasets", tags=["datasets"])


@router.get("/search")
def search(q: str = Query(min_length=2)):
    results, errors = [], {}
    for source, fetch in PROVIDERS.items():
        try:
            results += [{**item, "source": source} for item in fetch(q)]
        except (Exception, SystemExit) as e:
            errors[source] = type(e).__name__
    return {"results": results, "errors": errors}
