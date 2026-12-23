"""
Module: girvak/modules/content/router.py
Layer: Router
Purpose: The public content URLs. Serializes a page payload once, gives it an
         ETag so an unchanged page costs a 304, and exposes the operator call
         that drops the snapshot.

Dependencies:
    - SettingsDep: cache header values
    - require_admin: guards the refresh call

Called by: http/router.py (mount list)
Calls: modules/content/service.py
"""

from __future__ import annotations

import hashlib
import json
from typing import Annotated

from fastapi import APIRouter, Depends, Query, Request, Response, status
from pydantic import BaseModel
from starlette.responses import JSONResponse

from girvak.config import Settings
from girvak.http.deps import SettingsDep, require_admin
from girvak.modules.content.schemas import (
    AboutContent,
    ApplyContent,
    BuildTogetherContent,
    FellowContent,
    HomeContent,
    InvestingContent,
    PeopleContent,
    ProgramsContent,
    ReportsContent,
    VenturesContent,
)
from girvak.modules.content.service import ContentService, build_service
from girvak.modules.content.ventures import DEFAULT_PER_PAGE, Kind

router = APIRouter(prefix="/v1/content", tags=["content"])

# A filter longer than this is not a visitor narrowing a directory of a few
# dozen ventures; it is a query string someone is leaning on.
_MAX_FILTER_VALUES = 32
_MAX_QUERY_LENGTH = 100


def _service(settings: Settings) -> ContentService:
    return build_service(settings)


@router.get("/home", response_model=HomeContent, summary="Home page content")
async def home(request: Request, settings: SettingsDep) -> Response:
    """Content for `/`."""
    return _page(request, await _service(settings).home(), settings)


@router.get("/about", response_model=AboutContent, summary="About page content")
async def about(request: Request, settings: SettingsDep) -> Response:
    """Content for `/about`."""
    return _page(request, await _service(settings).about(), settings)


@router.get("/fellow", response_model=FellowContent, summary="Fellow program content")
async def fellow(request: Request, settings: SettingsDep) -> Response:
    """Content for `/fellow-program`."""
    return _page(request, await _service(settings).fellow_program(), settings)


@router.get("/people", response_model=PeopleContent, summary="People, grouped")
async def people(request: Request, settings: SettingsDep) -> Response:
    """Trustees, directors, team, fellows, alumni, and challengers."""
    return _page(request, await _service(settings).people(), settings)


@router.get("/apply", response_model=ApplyContent, summary="Open calls")
async def apply(request: Request, settings: SettingsDep) -> Response:
    """Content for `/apply`: every approved call, in Airtable order."""
    return _page(request, await _service(settings).apply(), settings)


@router.get("/programs", response_model=ProgramsContent, summary="Programs page")
async def programs(request: Request, settings: SettingsDep) -> Response:
    """Content for `/programs`: the category tiles and every approved program."""
    return _page(request, await _service(settings).programs(), settings)


@router.get(
    "/build-together", response_model=BuildTogetherContent, summary="Build-together page content"
)
async def build_together(request: Request, settings: SettingsDep) -> Response:
    """Content for `/build-together`."""
    return _page(request, await _service(settings).build_together(), settings)


@router.get("/investing", response_model=InvestingContent, summary="Investing page content")
async def investing(request: Request, settings: SettingsDep) -> Response:
    """Content for `/investing`."""
    return _page(request, await _service(settings).investing(), settings)


@router.get("/reports", response_model=ReportsContent, summary="Reports & publications")
async def reports(request: Request, settings: SettingsDep) -> Response:
    """Content for `/reports-publications`."""
    return _page(request, await _service(settings).reports(), settings)


@router.get("/ventures", response_model=VenturesContent, summary="Founders & ventures page")
async def ventures(
    request: Request,
    settings: SettingsDep,
    kind: Annotated[Kind, Query(description="Which tab to page through")] = "ventures",
    sector: Annotated[list[str], Query(description="Sector slug; repeat to widen")] = [],  # noqa: B006
    program: Annotated[list[str], Query(description="Programme slug; repeat to widen")] = [],  # noqa: B006
    year: Annotated[list[str], Query(description="Cohort key `26`; repeat to widen")] = [],  # noqa: B006
    q: Annotated[str, Query(description="Free text over name, description, founders")] = "",
    page: Annotated[int, Query(description="1-based; past the end clamps")] = 1,
    per_page: Annotated[int, Query(description="Cards per page; capped")] = DEFAULT_PER_PAGE,
) -> Response:
    """One page of `/founders-ventures`.

    Filtering and paging read the snapshot, never Airtable, so the ETag changes
    only when the filter does or when the snapshot is rebuilt.
    """
    payload = await _service(settings).ventures(
        kind=kind,
        sectors=sector[:_MAX_FILTER_VALUES],
        programs=program[:_MAX_FILTER_VALUES],
        years=year[:_MAX_FILTER_VALUES],
        q=q[:_MAX_QUERY_LENGTH],
        page=page,
        per_page=per_page,
    )
    return _page(request, payload, settings)


@router.post(
    "/refresh",
    status_code=status.HTTP_202_ACCEPTED,
    dependencies=[Depends(require_admin)],
    summary="Drop the content snapshot",
    responses={
        401: {"description": "UNAUTHENTICATED"},
        429: {"description": "RATE_LIMIT_EXCEEDED"},
    },
)
async def refresh(settings: SettingsDep) -> dict[str, str]:
    """Publish now: the next request re-reads Airtable.

    Operator call, guarded by the admin token and rate-limited by the transport
    layer. Nothing is written to Airtable.
    """
    _service(settings).refresh()
    return {"status": "refreshed"}


def _page(request: Request, payload: BaseModel, settings: Settings) -> Response:
    """Serialize a page once, then answer with it or with a 304.

    Args:
        request: The incoming request, read for If-None-Match.
        payload: The page model.
        settings: Source of the cache-header values.

    Returns:
        200 with the payload, or 304 when the client already has this version.
    """
    body = payload.model_dump_json().encode("utf-8")
    etag = f'"{hashlib.sha256(body).hexdigest()[:16]}"'
    headers = {
        "ETag": etag,
        "Cache-Control": (
            f"public, max-age={settings.content.http_max_age_seconds}, "
            f"stale-while-revalidate={settings.content.http_stale_while_revalidate_seconds}"
        ),
    }

    if request.headers.get("if-none-match") == etag:
        return Response(status_code=status.HTTP_304_NOT_MODIFIED, headers=headers)

    return JSONResponse(content=json.loads(body), headers=headers)
