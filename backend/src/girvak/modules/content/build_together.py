"""
Module: girvak/modules/content/build_together.py
Layer: Service
Purpose: Map the Airtable `worktogether` table onto the build-together page —
         seed first, then each fragment that exists. The footer's address and
         contacts are the site footer's, so they are edited in one place.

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
    BuildTogetherContent,
    FooterContact,
    PageFooter,
    PartnershipNumber,
    PartnershipWay,
)

_EMAIL = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")


def build(
    seed: BuildTogetherContent, page: Fragments, contact: FooterContact
) -> BuildTogetherContent:
    """Apply Airtable's partnership content on top of the seed.

    Args:
        seed: The committed build-together content.
        page: Rows of the Airtable `worktogether` table.
        contact: The site footer's address, e-mail and phone.

    Returns:
        The page as it should render now.
    """
    footer = _footer(seed.footer, contact)
    if not page:
        return seed.model_copy(update={"footer": footer})

    lead, accent = _headline(page.text_of("worktogether_about_headline"))
    about = paragraphs(page.text_of("worktogether_about_text"))
    cta = page.text_of("worktogether_contact_cta")
    email = _EMAIL.search(cta)

    return seed.model_copy(
        update={
            "seo_title": page.text_of("worktogether_seo_title") or seed.seo_title,
            "seo_description": page.text_of("worktogether_seo_description")
            or seed.seo_description,
            "headline_lead": lead if accent else seed.headline_lead,
            "headline_accent": accent or seed.headline_accent,
            "lede": about[0].replace("**", "") if about else seed.lede,
            "body": [strong(line) for line in about[1:]] if about else seed.body,
            "numbers": _numbers(page) or seed.numbers,
            "ways_headline": page.text_of("worktogether_ways_headline") or seed.ways_headline,
            "ways": _ways(page) or seed.ways,
            "contact_headline": page.text_of("worktogether_contact_headline")
            or seed.contact_headline,
            "contact_text": page.text_of("worktogether_contact_text") or seed.contact_text,
            "contact_cta": cta or seed.contact_cta,
            "contact_href": link_of(page.row("worktogether_contact_cta"), seed.contact_href),
            "contact_email": (email.group() if email else "") if cta else seed.contact_email,
            "footer": footer,
        }
    )


def _headline(value: str) -> tuple[str, str]:
    """Split the headline into the plain words and the accented ones.

    `**x**` marks the accent; without it, the last word is.
    """
    marked = re.match(r"^(.*?)\*\*(.+?)\*\*\s*$", value, re.DOTALL)
    if marked:
        return marked.group(1).strip(), marked.group(2).strip()
    lead, _, accent = value.strip().rpartition(" ")
    return lead, accent


def _numbers(page: Fragments) -> list[PartnershipNumber]:
    """One figure per row: the number on the first line, its label below."""
    numbers: list[PartnershipNumber] = []
    for row in page.numbered("worktogether_numbers_"):
        value, *label = paragraphs(text(field(row, "text"))) or [""]
        if value and label:
            numbers.append(PartnershipNumber(value=value, label=" ".join(label)))
    return numbers


def _ways(page: Fragments) -> list[PartnershipWay]:
    ways: list[PartnershipWay] = []
    for row in page.numbered("worktogether_ways_"):
        title = text(field(row, "text"))
        if not title:
            continue
        ways.append(
            PartnershipWay(
                title=title,
                description=text(field(row, "description")),
                image=page.image(row, FULL),
                image_alt=title,
            )
        )
    return ways


def _footer(seed: PageFooter, contact: FooterContact) -> PageFooter:
    return seed.model_copy(
        update={
            "address": contact.address or seed.address,
            "email": contact.email or seed.email,
            "phone": contact.phone or seed.phone,
        }
    )
