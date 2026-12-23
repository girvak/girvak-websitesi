"""
Module: tests/modules/content/test_build_together.py
Layer: Test
Purpose: How `worktogether` rows become the build-together page.

Dependencies: none
Called by: pytest
Calls: girvak/modules/content/build_together.py
"""

from __future__ import annotations

from girvak.infra.airtable.client import AirtableRecord
from girvak.modules.content import build_together, seeds
from girvak.modules.content.fragments import Fragments
from girvak.modules.content.schemas import FooterContact

_CONTACT = seeds.home().footer.contact


def _table(*rows: dict[str, object]) -> Fragments:
    return Fragments([AirtableRecord(id=f"rec{i}", fields=row) for i, row in enumerate(rows)], {})


def _build(*rows: dict[str, object], contact: FooterContact = _CONTACT):
    return build_together.build(seeds.build_together(), _table(*rows), contact)


def test_an_empty_table_keeps_the_seed() -> None:
    assert _build().ways == seeds.build_together().ways


def test_the_last_word_is_accented_and_the_first_paragraph_leads() -> None:
    content = _build(
        {"name": "worktogether_about_headline", "text": "Let's build together.\n"},
        {"name": "worktogether_about_text", "text": "Lead.\n\nWe are **one** <b>.\n"},
    )

    assert (content.headline_lead, content.headline_accent) == ("Let's build", "together.")
    assert content.lede == "Lead."
    assert content.body == ["We are <strong>one</strong> &lt;b&gt;."]


def test_numbers_and_ways_follow_their_row_numbers() -> None:
    content = _build(
        {"name": "worktogether_numbers_2", "text": "1,300\necosystem partners"},
        {"name": "worktogether_numbers_1", "text": "120\nprogram partners"},
        {"name": "worktogether_ways_2", "text": "Second", "description": "b"},
        {"name": "worktogether_ways_1", "text": "First", "description": "a"},
    )

    assert [n.value for n in content.numbers] == ["120", "1,300"]
    assert [(w.title, w.image) for w in content.ways] == [("First", ""), ("Second", "")]


def test_the_contact_email_is_read_out_of_the_sentence() -> None:
    content = _build(
        {
            "name": "worktogether_contact_cta",
            "text": "Contact A at a@example.org\n",
            "link": "mailto:a@example.org",
        }
    )

    assert (content.contact_email, content.contact_href) == (
        "a@example.org",
        "mailto:a@example.org",
    )


def test_the_footer_takes_its_contacts_from_the_site_footer() -> None:
    content = _build(contact=_CONTACT.model_copy(update={"phone": "1"}))

    assert content.footer.phone == "1"
