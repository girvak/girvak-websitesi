"""
Module: girvak/modules/content/reports.py
Layer: Service
Purpose: Map the Airtable `reports` table onto the reports & publications page:
         one row per report, newest first, with the filter choices that exist.

Dependencies: none
Called by: modules/content/service.py
Calls: modules/content/{fragments,schemas}.py
"""

from __future__ import annotations

from collections.abc import Sequence

from girvak.infra.airtable.client import AirtableRecord
from girvak.modules.content.fragments import field, safe_href, text
from girvak.modules.content.schemas import Report, ReportsContent, ReportType

# The base's choice -> how a row names it and how the filter does, in list order.
_TYPES = {
    "annual report": ("annual report", "annual reports"),
    "impact": ("impact", "impact"),
    "insight": ("insights", "insights"),
}


def build(seed: ReportsContent, records: Sequence[AirtableRecord]) -> ReportsContent:
    """Fill the page's list and filters from the table.

    A report with no file in either language is left out: there is nothing to open.

    Args:
        seed: The committed page copy, with no reports.
        records: Rows of the Airtable `reports` table.

    Returns:
        The reports page as it should render now.
    """
    reports: list[Report] = []
    for record in records:
        row = record.fields
        title = text(field(row, "name"))
        url_tr = safe_href(text(field(row, "url_tr")), "")
        url_en = safe_href(text(field(row, "url_eng", "url_en")), "")
        if not title or not (url_tr or url_en):
            continue
        kind = text(field(row, "type")).lower()
        reports.append(
            Report(
                title=title,
                type=kind,
                type_label=_TYPES.get(kind, (kind, kind))[0],
                year=text(field(row, "year")),
                url_tr=url_tr,
                url_en=url_en,
            )
        )

    order = list(_TYPES)
    reports.sort(
        key=lambda item: (
            -int(item.year) if item.year.isdigit() else 0,
            order.index(item.type) if item.type in order else len(order),
            item.title.casefold(),
        )
    )
    present = {item.type for item in reports if item.type}
    kinds = [key for key in order if key in present] + sorted(present - set(order))
    return seed.model_copy(
        update={
            "items": reports,
            "types": [
                ReportType(value=key, label=_TYPES.get(key, (key, key))[1]) for key in kinds
            ],
            "years": sorted({item.year for item in reports if item.year}, reverse=True),
        }
    )
