from fastapi import APIRouter, Query

from ..shared.interfaces import Language, Services

router = APIRouter(tags=["Statistics"])


@router.get("/stats")
def stats(
    services: Services, days: int = Query(7, ge=1, le=365), lang: Language = "en"
):
    return services.statistics.summary(days, lang)


@router.get("/stats/export")
def export(
    services: Services, days: int = Query(7, ge=1, le=365), lang: Language = "en"
):
    return services.statistics.export(days, lang)
