"""
Module: girvak/modules/content/investing.py
Layer: Service
Purpose: Map the Airtable `founderone` table (and the partner logos it names)
         onto the investing page — seed first, then each fragment that exists.

Dependencies: none
Called by: modules/content/service.py
Calls: modules/content/{fragments,markup,schemas}.py
"""

from __future__ import annotations

import re

from girvak.modules.content.fragments import (
    FULL,
    Fragments,
    field,
    link_of,
    paragraphs,
    text,
)
from girvak.modules.content.markup import strong
from girvak.modules.content.schemas import (
    CTA,
    AccentColor,
    InvestingContent,
    InvestingTile,
    Partner,
)

# The mosaic's colours, tile by tile, row by row, as the design lays them out.
_TILE_COLORS: tuple[AccentColor, ...] = (
    "teal",
    "coral",
    "ink",
    "coral",
    "ink",
    "teal",
    "ink",
    "teal",
    "coral",
)

# "$54.4M", "%42", "278,568", "1.503M": sign, digits, unit.
_FIGURE = re.compile(r"^([$€₺%]?)\s*(\d[\d,]*(?:\.\d+)?)\s*(\D{0,4})$")


def build(seed: InvestingContent, page: Fragments, partner: Fragments) -> InvestingContent:
    """Apply Airtable's Founder One content on top of the seed.

    Args:
        seed: The committed investing content.
        page: Rows of the Airtable `founderone` table.
        partner: Rows of the Airtable `partner` table.

    Returns:
        The investing page as it should render now.
    """
    if not page:
        return seed

    accent, rest = _headline(page.text_of("founderone_about_headline"))
    body = page.text_of("founderone_about_text")
    challenges = paragraphs(page.text_of("founderone_challenges_text"))

    return seed.model_copy(
        update={
            "seo_title": page.text_of("founderone_seo_title") or seed.seo_title,
            "seo_description": page.text_of("founderone_seo_description")
            or seed.seo_description,
            "hero_accent": accent or seed.hero_accent,
            "hero_rest": rest if accent else seed.hero_rest,
            "about_paragraphs": [strong(line) for line in paragraphs(body)]
            or seed.about_paragraphs,
            "about_image": page.image(page.row("founderone_about_text"), FULL)
            or seed.about_image,
            "challenges_headline": page.text_of("founderone_challenges_headline")
            or seed.challenges_headline,
            "challenges": [line.title() for line in challenges] or seed.challenges,
            "impact_headline": page.text_of("founderone_impact_headline")
            or seed.impact_headline,
            "impact_image": page.image(page.row("founderone_impact_headline"), FULL)
            or seed.impact_image,
            "impact": _impact(seed.impact, page),
            "partners_headline": page.text_of("founderone_partners_headline")
            or seed.partners_headline,
            "partners": _partners(seed.partners, partner),
            "links": _links(seed.links, page),
        }
    )


def _headline(value: str) -> tuple[str, str]:
    """Split the headline into its accented words and the rest.

    `**x**` marks the accent; without it, everything before the first comma is.
    """
    marked = re.match(r"^\s*\*\*(.+?)\*\*(.*)$", value, re.DOTALL)
    if marked:
        return marked.group(1), marked.group(2).rstrip()
    head, comma, tail = value.partition(",")
    return head.strip(), comma + tail.rstrip()


def _impact(seed: list[InvestingTile], page: Fragments) -> list[InvestingTile]:
    tiles: list[InvestingTile] = []
    # `numbered` leaves out `founderone_impact_headline`.
    for row in page.numbered("founderone_impact_"):
        figure_line, *label = paragraphs(text(field(row, "text"))) or [""]
        figure = _FIGURE.match(figure_line)
        if not figure or not label or len(tiles) == len(_TILE_COLORS):
            continue
        prefix, digits, suffix = figure.groups()
        index = len(tiles)
        tiles.append(
            InvestingTile(
                count=float(digits.replace(",", "")),
                decimals=len(digits.partition(".")[2]),
                grouped="," in digits,
                prefix=prefix,
                suffix=suffix,
                label=" ".join(label),
                desc=text(field(row, "hover text", "hover_text")),
                color=_TILE_COLORS[index],
                row=index // 3 + 1,
                col=index % 3 + 1,
            )
        )
    return tiles or seed


def _partners(seed: list[Partner], partner: Fragments) -> list[Partner]:
    """The seed names who is shown; logo and link come from the partner table."""
    rows = {
        text(field(row, "organization", "organisation", "name")).casefold(): row
        for row in partner.rows
    }
    partners: list[Partner] = []
    for shipped in seed:
        row = rows.get(shipped.name.casefold(), {})
        partners.append(
            Partner(
                name=shipped.name,
                logo=partner.logo(row) or shipped.logo,
                href=link_of(row, shipped.href),
            )
        )
    return partners


def _links(seed: list[CTA], page: Fragments) -> list[CTA]:
    links = [
        CTA(label=text(field(row, "text")), href=link_of(row))
        for row in page.numbered("founderone_link_")
        if text(field(row, "text"))
    ]
    return links or seed
