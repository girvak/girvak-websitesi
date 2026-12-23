"""
Module: girvak/modules/content/service.py
Layer: Service
Purpose: The one way a page gets its content. Reads Airtable at most once per
         TTL, keeps the last good result for an outage, and falls back to the
         committed seed. Sending anything back to Airtable is not done here —
         this side of the system only reads.

         No visitor waits on Airtable once a page has been built. The snapshots
         are filled when the process starts (`warm_up`), and when one runs out
         of TTL the last good copy is handed over at once while a single rebuild
         runs behind the request. Only an operator's refresh, which asked for
         what Airtable holds now, waits for the read.

Dependencies:
    - Settings: source, TTL, table names, spotlight size
    - SnapshotCache: the per-process snapshot
    - MediaMirror: non-expiring image URLs
    - RecordSource: the rows (absent when the source is the seed)

Called by: modules/content/router.py
Calls: infra/airtable/client.py, infra/cache/snapshot.py,
       infra/storage/media_mirror.py,
       modules/content/{home,about,fellow,people,apply,programs,investing,reports,build_together,seeds}.py
"""

from __future__ import annotations

import asyncio
import time
from collections.abc import Awaitable, Callable, Sequence
from functools import cache as memoize
from typing import Any, Protocol, TypeVar, cast

from pydantic import TypeAdapter, ValidationError

from girvak.config import Settings
from girvak.infra.airtable.client import AirtableRecord
from girvak.infra.airtable.client import client as airtable_client
from girvak.infra.cache.snapshot import SnapshotCache, cache
from girvak.infra.storage.content_backup import ContentBackup, build_backup
from girvak.infra.storage.media_mirror import AttachmentRef, MediaMirror, mirror
from girvak.modules.content import about as about_page
from girvak.modules.content import apply as apply_page
from girvak.modules.content import build_together as build_together_page
from girvak.modules.content import fellow as fellow_page
from girvak.modules.content import home as home_page
from girvak.modules.content import investing as investing_page
from girvak.modules.content import people as people_page
from girvak.modules.content import programs as programs_page
from girvak.modules.content import reports as reports_page
from girvak.modules.content import seeds
from girvak.modules.content import ventures as ventures_page
from girvak.modules.content.fragments import FULL, LARGE, Fragments, collect_refs, logo_refs
from girvak.modules.content.schemas import (
    AboutContent,
    ApplyContent,
    BuildTogetherContent,
    Fellow,
    FellowContent,
    HomeContent,
    InvestingContent,
    PeopleContent,
    ProgramsContent,
    ReportsContent,
    VenturesContent,
)
from girvak.modules.content.ventures import VenturesData
from girvak.shared.errors import ServiceUnavailableError
from girvak.shared.logging import LoggerName, get_logger

_logger = get_logger(LoggerName.SYSTEM)

# How many fellow cards the home belt shows. A display rule, so it lives with
# the page rather than in Settings.
SPOTLIGHT_COUNT = 8

HOME_KEY = "home"
ABOUT_KEY = "about"
FELLOW_KEY = "fellow"
PEOPLE_KEY = "people"
VENTURES_KEY = "ventures"
APPLY_KEY = "apply"
PROGRAMS_KEY = "programs"
BUILD_TOGETHER_KEY = "build-together"
INVESTING_KEY = "investing"
REPORTS_KEY = "reports"

ValueT = TypeVar("ValueT")


@memoize
def _adapter(model: type) -> TypeAdapter[Any]:
    """The (de)serialiser for one snapshot type; building it is not free."""
    return TypeAdapter(model)


# After a rebuild fails, the last good copy stays the answer for this long before
# Airtable is tried again — so an outage costs one attempt per interval, not one
# per visitor.
_RETRY_AFTER_FAILURE_SECONDS = 30

# Rebuilds running behind a request. Held here because the event loop keeps only
# a weak reference to a task, and a rebuild must not be collected half way.
_background: set[asyncio.Task[None]] = set()


def pending_revalidations() -> list[asyncio.Task[None]]:
    """Rebuilds still running behind a request. Read by tests and diagnostics."""
    return list(_background)


class RecordSource(Protocol):
    """What this service needs from a content source: rows of a named table.

    Typed as a capability rather than as AirtableClient so the page rules never
    depend on the vendor, and so a test can hand in rows directly.
    """

    async def list_records(self, table: str) -> list[AirtableRecord]:
        """Return every row of one table."""
        ...


class ContentService:
    """Page content, as the site reads it."""

    def __init__(
        self,
        settings: Settings,
        cache: SnapshotCache,
        mirror: MediaMirror,
        client: RecordSource | None,
        backup: ContentBackup | None = None,
    ) -> None:
        self._settings = settings
        self._cache = cache
        self._mirror = mirror
        self._client = client
        self._backup = backup

    async def home(self) -> HomeContent:
        """The home page.

        The fellow belt is sampled when the snapshot is built, not per request,
        so the payload has a stable ETag for the length of one TTL window.

        Returns:
            Home content — from Airtable, the last good snapshot, or the seed.
        """
        return await self._snapshot(HOME_KEY, self._build_home, seeds.home, HomeContent)

    async def about(self) -> AboutContent:
        """The about page.

        Returns:
            About content — from Airtable, the last good snapshot, or the seed.
        """
        return await self._snapshot(ABOUT_KEY, self._build_about, seeds.about, AboutContent)

    async def fellow_program(self) -> FellowContent:
        """The fellow-program page.

        Returns:
            Fellow content — from Airtable, the last good snapshot, or the seed.
        """
        return await self._snapshot(FELLOW_KEY, self._build_fellow, seeds.fellow, FellowContent)

    async def people(self) -> PeopleContent:
        """Trustees, directors, team, fellows, alumni, challengers.

        Returns:
            People content. There is no seed for people, so an outage with no
            previous snapshot returns empty groups and the page renders its
            empty state rather than inventing names.
        """
        return await self._snapshot(PEOPLE_KEY, self._build_people, _empty_people, PeopleContent)

    async def apply(self) -> ApplyContent:
        """The open calls on /apply.

        Returns:
            Apply content. There is no seed of calls: a deadline and a form link
            in the repo would go stale, so an outage with no previous snapshot
            shows no cards rather than invented ones.
        """
        return await self._snapshot(APPLY_KEY, self._build_apply, ApplyContent, ApplyContent)

    async def programs(self) -> ProgramsContent:
        """The /programs page: the category tiles and their programs.

        Returns:
            Programs content. No seed: an outage with no previous snapshot shows
            no tiles rather than invented programs.
        """
        return await self._snapshot(
            PROGRAMS_KEY, self._build_programs, ProgramsContent, ProgramsContent
        )

    async def investing(self) -> InvestingContent:
        """The /investing (Founder One) page.

        Returns:
            Investing content — from Airtable, the last good snapshot, or the seed.
        """
        return await self._snapshot(
            INVESTING_KEY, self._build_investing, seeds.investing, InvestingContent
        )

    async def build_together(self) -> BuildTogetherContent:
        """The /build-together (partnerships) page.

        Returns:
            Page content — from Airtable, the last good snapshot, or the seed.
        """
        return await self._snapshot(
            BUILD_TOGETHER_KEY,
            self._build_build_together,
            seeds.build_together,
            BuildTogetherContent,
        )

    async def reports(self) -> ReportsContent:
        """The reports & publications page.

        Returns:
            Reports content. The seed holds only the page copy, so an outage with
            no previous snapshot shows no reports.
        """
        return await self._snapshot(REPORTS_KEY, self._build_reports, seeds.reports, ReportsContent)

    async def ventures(
        self,
        *,
        kind: ventures_page.Kind = "ventures",
        sectors: Sequence[str] = (),
        programs: Sequence[str] = (),
        years: Sequence[str] = (),
        q: str = "",
        page: int = 1,
        per_page: int = ventures_page.DEFAULT_PER_PAGE,
    ) -> VenturesContent:
        """One page of one tab of the founders & ventures directory.

        The whole directory is mapped once per TTL and the filter and page
        number are applied to that snapshot, so paging and filtering cost
        Airtable nothing — and no visitor waits for the read that refills it.

        Args:
            kind: Which tab to page through — `ventures` or `founders`.
            sectors: Sector slugs to keep; empty means every sector.
            programs: Programme slugs to keep; empty means every programme.
            years: Cohort keys (`26`) to keep; empty means every cohort.
            q: Free text over name, description and founder names.
            page: 1-based page number, clamped to the last page.
            per_page: Cards per page, capped by the mapping.

        Returns:
            The page payload, with facet counts and the echoed filter.
        """
        data = await self._snapshot(
            VENTURES_KEY, self._build_ventures, _empty_ventures, VenturesData
        )
        return ventures_page.select(
            data,
            kind=kind,
            sectors=sectors,
            programs=programs,
            years=years,
            q=q,
            page=page,
            per_page=per_page,
        )

    def refresh(self) -> None:
        """Drop the snapshots so the next request re-reads Airtable.

        Fallbacks are kept, and downloads that failed are allowed to retry.
        """
        self._cache.clear()
        self._mirror.reset_failures()
        _logger.info("content_cache_cleared")

    async def _snapshot(
        self,
        key: str,
        build: Callable[[], Awaitable[ValueT]],
        fallback: Callable[[], ValueT],
        model: type,
    ) -> ValueT:
        cached = cast(ValueT | None, self._cache.get(key))
        if cached is not None:
            return cached

        # Past its TTL but built before: answer with it now and rebuild behind
        # the request, so no visitor waits on Airtable. A first-ever build (or
        # one an operator just asked for) has nothing to hand over and waits.
        stale = cast(ValueT | None, self._cache.get_stale(key))
        if stale is not None:
            task = asyncio.create_task(self._rebuild_behind(key, build, model))
            _background.add(task)
            task.add_done_callback(_background.discard)
            return stale

        async with self._cache.lock(key):
            # Another request may have filled it while this one waited.
            cached = cast(ValueT | None, self._cache.get(key))
            if cached is not None:
                return cached

            try:
                value = await build()
            except ServiceUnavailableError as exc:
                stale = cast(ValueT | None, self._cache.get_fallback(key))
                served = "stale"
                if stale is None:
                    # A restart lost the in-memory copy: the one on disk is the
                    # latest the site showed, newer than the repo's seed.
                    stale = await self._load_backup(key, model)
                    served = "backup"
                    if stale is not None:
                        self._cache.set_fallback(key, stale)
                        # One attempt per interval, not one per visitor.
                        self._cache.set(key, stale, ttl=_RETRY_AFTER_FAILURE_SECONDS)
                _logger.warning(
                    "content_source_unavailable",
                    extra={
                        "page": key,
                        "served": served if stale is not None else "seed",
                        "reason": str(exc),
                    },
                )
                return stale if stale is not None else fallback()

            self._cache.set(key, value)
            self._cache.set_fallback(key, value)
            await self._save_backup(key, model, value)
            return value

    async def _rebuild_behind(
        self, key: str, build: Callable[[], Awaitable[ValueT]], model: type
    ) -> None:
        """Rebuild one snapshot after its TTL ran out, with nobody waiting.

        Under the key's lock and re-checked inside it, so a burst of requests
        that all saw the expiry does one read between them.
        """
        async with self._cache.lock(key):
            if self._cache.get(key) is not None:
                return
            try:
                value = await build()
            except Exception as exc:
                # Whatever went wrong, the last good copy is still the answer.
                # Keep it fresh for a short while so the next visitors do not each
                # trigger another read of a source that just failed.
                stale = self._cache.get_fallback(key)
                _logger.warning(
                    "content_rebuild_failed",
                    extra={"page": key, "served": "stale", "reason": str(exc)},
                )
                if stale is not None:
                    self._cache.set(key, stale, ttl=_RETRY_AFTER_FAILURE_SECONDS)
                return
            self._cache.set(key, value)
            self._cache.set_fallback(key, value)
            await self._save_backup(key, model, value)

    async def _save_backup(self, key: str, model: type, value: object) -> None:
        """Write the snapshot to disk. Never raises: a full disk must not cost a page."""
        if self._backup is None or self._client is None:
            return  # nothing to back up: the seed is already in the repo
        try:
            data = _adapter(model).dump_json(value)
            await asyncio.to_thread(self._backup.save, key, data)
        except Exception as exc:
            _logger.warning("content_backup_failed", extra={"page": key, "reason": str(exc)})

    async def _load_backup(self, key: str, model: type) -> Any | None:
        """The snapshot last written to disk, or None when absent or no longer valid."""
        if self._backup is None:
            return None
        data = await asyncio.to_thread(self._backup.load, key)
        if data is None:
            return None
        try:
            return _adapter(model).validate_json(data)
        except ValidationError as exc:
            # Written by an older version of the schema: as good as no backup.
            _logger.warning("content_backup_invalid", extra={"page": key, "reason": str(exc)[:200]})
            return None

    def _media_urls(self, refs: list[AttachmentRef]) -> dict[str, str]:
        """URLs for a set of attachments, without waiting on any download.

        Missing files are handed out as Airtable URLs and fetched in the
        background, so a cold mirror slows nothing down (16-performance: vendor
        I/O does not belong in a request).

        Args:
            refs: Attachments this page needs.

        Returns:
            The URL map the mapping pass reads.
        """
        urls, missing = self._mirror.resolve(refs)
        self._mirror.fetch_in_background(missing)
        return urls

    async def _build_home(self) -> HomeContent:
        seed = seeds.home()
        if self._client is None:
            return seed

        tables = self._settings.airtable
        home_records = await self._client.list_records(tables.table_home)
        partner_records = await self._client.list_records(tables.table_partner)
        media = self._media_urls(collect_refs(home_records, FULL) + logo_refs(partner_records))

        content = home_page.build(
            seed,
            Fragments(home_records, media),
            Fragments(partner_records, media),
        )

        belt = await self._fellow_belt()
        return content.model_copy(update={"fellows": belt}) if belt else content

    async def _build_about(self) -> AboutContent:
        seed = seeds.about()
        if self._client is None:
            return seed
        records = await self._client.list_records(self._settings.airtable.table_about)
        media = self._media_urls(collect_refs(records, FULL))
        return about_page.build(seed, Fragments(records, media))

    async def _build_fellow(self) -> FellowContent:
        seed = seeds.fellow()
        if self._client is None:
            return seed
        records = await self._client.list_records(self._settings.airtable.table_fellow)
        media = self._media_urls(collect_refs(records, FULL))
        return fellow_page.build(seed, Fragments(records, media))

    async def _build_investing(self) -> InvestingContent:
        seed = seeds.investing()
        if self._client is None:
            return seed
        tables = self._settings.airtable
        records = await self._client.list_records(tables.table_founderone)
        partners = await self._client.list_records(tables.table_partner)
        media = self._media_urls(collect_refs(records, FULL) + logo_refs(partners))
        return investing_page.build(seed, Fragments(records, media), Fragments(partners, media))

    async def _build_build_together(self) -> BuildTogetherContent:
        seed = seeds.build_together()
        if self._client is None:
            return seed
        records = await self._client.list_records(self._settings.airtable.table_worktogether)
        media = self._media_urls(collect_refs(records, FULL))
        home = await self.home()
        return build_together_page.build(seed, Fragments(records, media), home.footer.contact)

    async def _build_reports(self) -> ReportsContent:
        seed = seeds.reports()
        if self._client is None:
            return seed
        records = await self._client.list_records(self._settings.airtable.table_reports)
        return reports_page.build(seed, records)

    async def _build_apply(self) -> ApplyContent:
        if self._client is None:
            return ApplyContent()
        records = await self._client.list_records(self._settings.airtable.table_applications)
        page = await self._client.list_records(self._settings.airtable.table_apply)
        return apply_page.build(records, page)

    async def _build_programs(self) -> ProgramsContent:
        if self._client is None:
            return ProgramsContent()
        tables = self._settings.airtable
        categories = await self._client.list_records(tables.table_program_categories)
        programs = await self._client.list_records(tables.table_programs)
        sectors = await self._client.list_records(tables.table_sectors)
        partners = await self._client.list_records(tables.table_partner)
        media = self._media_urls(programs_page.media_refs(categories, programs, partners))
        return programs_page.build(categories, programs, sectors, media, partners)

    async def _build_ventures(self) -> VenturesData:
        copy = seeds.ventures()
        if self._client is None:
            return VenturesData(copy=copy, items=(), founders=())

        tables = self._settings.airtable
        venture_records = await self._client.list_records(tables.table_ventures)
        sector_records = await self._client.list_records(tables.table_sectors)
        program_records = await self._client.list_records(tables.table_programs)
        people_records = await self._client.list_records(tables.table_people)

        media = self._media_urls(ventures_page.media_refs(venture_records, people_records))
        return ventures_page.build(
            copy, venture_records, sector_records, program_records, people_records, media
        )

    async def _build_people(self) -> PeopleContent:
        if self._client is None:
            return _empty_people()
        records = await self._client.list_records(self._settings.airtable.table_people)
        return people_page.build(Fragments(records, self._people_media(records)))

    def _people_media(self, records: list[AirtableRecord]) -> dict[str, str]:
        # Person cards render at 200-400px, so they use Airtable's `large`
        # rendition; `full` cost roughly twelve times the bytes for no visible
        # gain and made the trustees page enormous.
        return self._media_urls(collect_refs(records, LARGE, "photo", "attachments", "image"))

    async def _fellow_belt(self) -> list[Fellow]:
        """Sample the home belt from the people snapshot.

        Reuses the people snapshot instead of pulling the table a second time.

        Returns:
            The cards for this snapshot, or an empty list when no fellow has a
            photo yet.
        """
        people = await self.people()
        pool = [
            Fellow(
                year=person.year,
                name=f"{person.first} {person.last}".strip(),
                university=person.university,
                department=person.department,
                image=person.photo,
                color="teal",
            )
            for person in people.fellows
            if person.photo
        ]
        return people_page.spotlight(pool, SPOTLIGHT_COUNT)


def build_service(settings: Settings) -> ContentService:
    """The service, wired to the process's cache, media mirror and Airtable client."""
    return ContentService(settings, cache(), mirror(), airtable_client(), build_backup(settings))


async def warm_up(service: ContentService) -> None:
    """Fill every snapshot, so the first visitor after a start waits for nothing.

    A cold read of the home page or the ventures directory is several seconds of
    Airtable — longer than the site is willing to wait — and every deploy would
    otherwise hand that to whoever arrives first. Run behind the process start,
    not in front of it: the API answers health checks while this works, and a
    page requested in the meantime simply waits on the same rebuild.

    One page at a time, in an order where the home belt finds the people it
    samples already built, to stay well inside Airtable's request rate. A page
    that fails is logged and skipped; the others still fill.

    Args:
        service: The service to fill.
    """
    started = time.monotonic()
    pages: tuple[tuple[str, Callable[[], Awaitable[object]]], ...] = (
        (PEOPLE_KEY, service.people),
        (HOME_KEY, service.home),
        (ABOUT_KEY, service.about),
        (FELLOW_KEY, service.fellow_program),
        (VENTURES_KEY, service.ventures),
        (APPLY_KEY, service.apply),
        (PROGRAMS_KEY, service.programs),
        (INVESTING_KEY, service.investing),
        (REPORTS_KEY, service.reports),
        (BUILD_TOGETHER_KEY, service.build_together),
    )
    for name, read in pages:
        try:
            await read()
        except Exception as exc:
            _logger.warning("content_warm_failed", extra={"page": name, "reason": str(exc)})
    _logger.info("content_warmed", extra={"seconds": round(time.monotonic() - started, 1)})


def _empty_ventures() -> VenturesData:
    return VenturesData(copy=seeds.ventures(), items=(), founders=())


def _empty_people() -> PeopleContent:
    return PeopleContent(trustees=[], directors=[], team=[], fellows=[], alumni=[], challengers=[])
