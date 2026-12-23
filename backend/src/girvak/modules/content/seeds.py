"""
Module: girvak/modules/content/seeds.py
Layer: Service
Purpose: The committed copy of every page. It is what the site serves before
         Airtable is configured, and what a missing fragment falls back to, so
         the site never renders an empty band.

Dependencies: none
Called by: modules/content/service.py
Calls: modules/content/schemas.py
"""

from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path

from pydantic import BaseModel

from girvak.modules.content.schemas import (
    AboutContent,
    BuildTogetherContent,
    FellowContent,
    HomeContent,
    InvestingContent,
    ProgramStat,
    ReportsContent,
    VenturesCopy,
)

_DATA_DIR = Path(__file__).parent / "data"


@lru_cache(maxsize=1)
def home() -> HomeContent:
    """The shipped home page.

    Returns:
        Seed content, parsed once per process.
    """
    return HomeContent.model_validate(_read("home.json"))


@lru_cache(maxsize=1)
def about() -> AboutContent:
    """The shipped about page.

    Returns:
        Seed content, parsed once per process.
    """
    return AboutContent.model_validate(_read("about.json"))


@lru_cache(maxsize=1)
def fellow() -> FellowContent:
    """The shipped fellow-program page.

    Returns:
        Seed content, parsed once per process.
    """
    return FellowContent.model_validate(_read("fellow.json"))


@lru_cache(maxsize=1)
def investing() -> InvestingContent:
    """The shipped investing page.

    Returns:
        Seed content, parsed once per process.
    """
    return InvestingContent.model_validate(_read("investing.json"))


@lru_cache(maxsize=1)
def build_together() -> BuildTogetherContent:
    """The shipped build-together page.

    Returns:
        Seed content, parsed once per process.
    """
    return BuildTogetherContent.model_validate(_read("build_together.json"))


@lru_cache(maxsize=1)
def reports() -> ReportsContent:
    """The shipped reports page copy. There is no seed list of reports.

    Returns:
        Seed copy, parsed once per process.
    """
    return ReportsContent.model_validate(_read("reports.json"))


@lru_cache(maxsize=1)
def ventures() -> VenturesCopy:
    """The shipped founders & ventures copy.

    Only the page's words: the ventures themselves are Airtable's, and there is
    no seed list of them — an outage with no snapshot shows the empty state
    rather than a stale directory of companies.

    Returns:
        Seed copy, parsed once per process.
    """
    return VenturesCopy.model_validate(_read("ventures.json"))


class ProgramDetailSeed(BaseModel):
    """The committed copy of one program's page, keyed by the program's slug."""

    body: list[str] = []
    stats: list[ProgramStat] = []
    for_who: list[str] = []
    what_happens: list[str] = []
    partner: str = ""


@lru_cache(maxsize=1)
def program_details() -> dict[str, ProgramDetailSeed]:
    """The shipped program pages; a program not listed here has no committed copy.

    Returns:
        Seeds by program slug, parsed once per process.
    """
    raw = _read("program_details.json")
    assert isinstance(raw, dict)
    return {slug: ProgramDetailSeed.model_validate(value) for slug, value in raw.items()}


def _read(name: str) -> object:
    with (_DATA_DIR / name).open(encoding="utf-8") as handle:
        return json.load(handle)
