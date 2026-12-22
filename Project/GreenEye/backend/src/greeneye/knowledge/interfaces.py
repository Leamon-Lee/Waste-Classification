from fastapi import APIRouter, HTTPException

from ..shared.interfaces import Language, Services

router = APIRouter(tags=["Knowledge"])


@router.get("/labels")
def labels(services: Services):
    keys = list(services.knowledge.repository.all("en"))
    return {"count": len(keys), "labels": keys}


@router.get("/categories")
def categories(services: Services, lang: Language = "en"):
    return services.knowledge.categories(lang)


@router.get("/guides")
@router.get("/guides/search")
def guides(services: Services, q: str = "", lang: Language = "en"):
    return services.knowledge.search(lang, q)


@router.get("/guides/{label}")
def guide(label: str, services: Services, lang: Language = "en"):
    item = services.knowledge.repository.all(lang).get(label)
    if not item:
        raise HTTPException(404, "Guide not found.")
    return dict(label=label, **item.public())
