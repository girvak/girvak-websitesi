"""
Module: girvak/modules/content/schemas.py
Layer: Schema
Purpose: The page payloads /v1/content/* returns. For a read-only projection of
         Airtable there is no second internal shape: these models are both the
         contract and the value the mapping produces.

Dependencies: none
Called by: modules/content/{router,service,home,about,fellow,people}.py
Calls: nothing
"""

from __future__ import annotations

from datetime import date
from typing import Literal

from pydantic import BaseModel, ConfigDict

AccentColor = Literal["teal", "coral", "ink"]


class _Frozen(BaseModel):
    """Content is computed, then read. Nothing mutates it in place."""

    model_config = ConfigDict(frozen=True)


class CTA(_Frozen):
    """A labelled link."""

    label: str
    href: str


class SEO(_Frozen):
    """Title and description of one page."""

    title: str
    description: str


class Hero(_Frozen):
    """Home hero: static lead text plus the word the belt rotates through."""

    base_text: str
    rotator_words: list[str]
    # Split so the middle clause can carry the coral highlight.
    subhead_pre: str
    subhead_highlight: str
    subhead_post: str
    ctas: list[CTA]
    images: list[str]


class ImpactTile(_Frozen):
    """One counter tile in the 3x3 impact mosaic."""

    count: float
    decimals: int = 0
    prefix: str = ""
    suffix: str = ""
    label: str
    desc: str
    color: AccentColor
    row: int
    col: int


class WhatWeDoCard(_Frozen):
    """A flip card: front lead/sub, back eyebrow/text."""

    href: str
    image: str
    lead: str
    sub: str
    eyebrow: str
    text: str
    color: AccentColor


class Fellow(_Frozen):
    """One fellow card on the home belt."""

    year: str
    name: str
    university: str
    department: str = ""
    image: str
    color: AccentColor


class Partner(_Frozen):
    """A partner logo and where it links."""

    name: str
    logo: str
    href: str = "#"


class Partners(_Frozen):
    """The partners band."""

    headline_pre: str
    headline_highlight: str
    sub: str
    ctas: list[CTA]
    featured: Partner
    logos: list[Partner]


class FooterContact(_Frozen):
    """Address block in the footer."""

    address: str
    email: str
    phone: str
    phone_href: str


class Footer(_Frozen):
    """Footer, shared by every page."""

    newsletter_title: str
    newsletter_text: str
    brand_text: str
    explore_links: list[CTA]
    contact: FooterContact
    copyright: str


class HomeContent(_Frozen):
    """Everything the home page renders."""

    seo: SEO
    hero: Hero
    impact: list[ImpactTile]
    impact_image: str = "/images/impact-photo.jpg"
    what_we_do: list[WhatWeDoCard]
    fellows: list[Fellow]
    fellows_headline: str = "meet our fellows"
    fellows_cta: CTA = CTA(label="see all fellows", href="/fellows")
    partners: Partners
    footer: Footer


class Person(_Frozen):
    """One person from the Airtable `people` table.

    `first`/`last` are split from the Airtable `name`. `roles` keeps the raw
    tags (mh = trustees, yk = directors, team, fellow, alumni, challenger).
    """

    first: str
    last: str = ""
    company: str = ""
    position: str = ""
    university: str = ""
    department: str = ""
    photo: str = ""
    linkedin: str = ""
    roles: list[str] = []
    year: str = ""


class PeopleContent(_Frozen):
    """People, grouped the way the pages show them."""

    trustees: list[Person]
    directors: list[Person]
    team: list[Person]
    fellows: list[Person]
    alumni: list[Person]
    challengers: list[Person]


class AboutMission(_Frozen):
    """Mission block on the about page."""

    kicker: str
    headline: str
    image: str = ""


class AboutWwsStrip(_Frozen):
    """One "what we solve" strip."""

    label: str
    headline: str
    desc: str
    overlay_color: str
    image: str = ""
    href: str = "#"


class AboutSectionHead(_Frozen):
    """Heading pair above a people section."""

    headline: str
    subheadline: str = ""


class AboutCtaBand(_Frozen):
    """A full-width band with one call to action."""

    headline: str
    text: str
    cta_label: str
    cta_href: str = "#"


class AboutContent(_Frozen):
    """Everything the about page renders."""

    seo_title: str
    seo_description: str
    hero_html: str
    about_paragraphs: list[str]
    mission: AboutMission
    story_headline: str
    story_paragraphs: list[str]
    what_we_solve_headline: str
    what_we_solve_strips: list[AboutWwsStrip]
    trustees: AboutSectionHead
    directors: AboutSectionHead
    team: AboutSectionHead
    reports: AboutCtaBand
    work_with_us: AboutCtaBand


class FellowCta(_Frozen):
    """A call to action on the fellow-program page."""

    label: str = ""
    href: str = "#"


class FellowHowBlock(_Frozen):
    """ "How it works" block: label, paragraphs, closing kicker."""

    label: str = ""
    paragraphs: list[str] = []
    kicker: str = ""


class FellowExpectCard(_Frozen):
    """One "what to expect" card."""

    name: str = ""
    desc: str = ""
    image: str = ""
    cap: str = ""


class FellowWydItem(_Frozen):
    """One "what you'll do" item on the challenger belt."""

    text: str = ""
    image: str = ""


class FellowContent(_Frozen):
    """Fellow + Challenger program page."""

    hero_image: str = ""
    hero_headline: str = ""
    hero_headline_html: str = ""
    hero_cta_primary: FellowCta = FellowCta()
    hero_cta_secondary: FellowCta = FellowCta()
    about_html: str = ""

    application: FellowHowBlock = FellowHowBlock()
    selection: FellowHowBlock = FellowHowBlock()

    what_to_expect_headline: str = ""
    what_to_expect: list[FellowExpectCard] = []

    fellows_headline: str = ""
    fellows_cta: FellowCta = FellowCta()

    alumni_headline: str = ""
    alumni_headline_html: str = ""
    alumni_intro: str = ""
    alumni_label: str = ""
    alumni_bullets: list[str] = []
    alumni_cta: FellowCta = FellowCta()

    giveback_headline: str = ""
    giveback_headline_html: str = ""
    giveback_lead: str = ""
    giveback_body: str = ""
    giveback_cta: FellowCta = FellowCta()

    challenger_hero_image: str = ""
    challenger_hero_headline: str = ""
    challenger_hero_headline_html: str = ""
    challenger_paragraphs: list[str] = []
    challenger_cta_primary: FellowCta = FellowCta()
    challenger_cta_secondary: FellowCta = FellowCta()
    challenger_application: FellowHowBlock = FellowHowBlock()
    challenger_selection: FellowHowBlock = FellowHowBlock()

    what_youll_do_headline: str = ""
    what_youll_do: list[FellowWydItem] = []

    challengers_headline: str = ""
    challengers_cta: FellowCta = FellowCta()


class VentureFounder(_Frozen):
    """One founder of a venture, as the card shows them."""

    name: str
    title: str = ""
    photo: str = ""
    linkedin: str = ""
    # Cohort year, already rendered the way the cards print it: `’26`.
    year: str = ""


class Venture(_Frozen):
    """One row of the Airtable `ventures` table, with its links resolved.

    `sectors` and `programs` hold slugs (what a filter matches on) alongside the
    labels the card prints, so the browser never sees an Airtable record id.
    """

    slug: str
    name: str
    description: str = ""
    description_tr: str = ""
    website: str = ""
    # The cohort the venture is shown under — its founders'. Ventures have no
    # year of their own in the base.
    year: str = ""
    logo: str = ""
    logo_white: str = ""
    sectors: list[str] = []
    sector_slugs: list[str] = []
    programs: list[str] = []
    program_slugs: list[str] = []
    founders: list[VentureFounder] = []


class FounderCard(_Frozen):
    """One card on the page's founders tab.

    Built from a `people` row tagged `founder` — the same way trustees and
    fellows are built — not from the venture link. Most founders have no
    venture on the site yet; they are founders all the same.
    """

    slug: str
    name: str
    year: str = ""
    photo: str = ""
    linkedin: str = ""
    # The company printed under the name: their published venture, falling back
    # to the person's own `organisation`. Empty when neither is set.
    venture: str = ""
    # Set only when that company is a published venture, so the card can link.
    venture_slug: str = ""
    # Where clicking the card goes — their venture's site. Empty means the card
    # is not a link.
    website: str = ""
    # What else the `people` row says about them. Not printed on the card; the
    # page's search reads them, so it covers the person's whole row.
    company: str = ""
    position: str = ""
    university: str = ""
    department: str = ""
    sectors: list[str] = []
    sector_slugs: list[str] = []
    programs: list[str] = []
    program_slugs: list[str] = []


class Facet(_Frozen):
    """One filter choice, with how many ventures it would leave."""

    value: str
    label: str
    count: int


class PageInfo(_Frozen):
    """Where the visitor is in the result set."""

    page: int
    per_page: int
    total: int
    total_pages: int
    has_prev: bool
    has_next: bool


class VenturesQuery(_Frozen):
    """The filter and page the response was built for, echoed back.

    The page renders its own controls from this, so a link the visitor shares
    reopens exactly the view they were looking at.
    """

    sectors: list[str] = []
    programs: list[str] = []
    years: list[str] = []
    q: str = ""


class VenturesCopy(_Frozen):
    """The page's own words. Everything here comes from the committed seed.

    Kept apart from the records so the two can move independently: the ventures
    themselves are Airtable's, this text is the repository's.
    """

    seo: SEO
    headline: str = ""
    # The headline again, with the design's italic clause marked up.
    headline_html: str = ""
    intro: str = ""
    tab_founders: str = "founders"
    tab_ventures: str = "ventures"
    filter_sector_label: str = "sector"
    filter_program_label: str = "program"
    filter_year_label: str = "year"
    filter_all_sectors: str = "all sectors"
    filter_all_programs: str = "all programs"
    filter_all_years: str = "all years"
    reset_label: str = "clear filters"
    search_label: str = "search"
    search_placeholder: str = "type a name"
    empty_text: str = ""


class VenturesContent(_Frozen):
    """The founders & ventures page: copy, one page of ventures, and the facets."""

    seo: SEO
    headline: str = ""
    headline_html: str = ""
    intro: str = ""
    tab_founders: str = "founders"
    tab_ventures: str = "ventures"
    filter_sector_label: str = "sector"
    filter_program_label: str = "program"
    filter_year_label: str = "year"
    filter_all_sectors: str = "all sectors"
    filter_all_programs: str = "all programs"
    filter_all_years: str = "all years"
    reset_label: str = "clear filters"
    search_label: str = "search"
    search_placeholder: str = "type a name"
    empty_text: str = ""

    # Which list `items`/`founders` and `page` describe.
    kind: Literal["ventures", "founders"] = "ventures"
    items: list[Venture] = []
    founders: list[FounderCard] = []
    page: PageInfo
    sectors: list[Facet] = []
    programs: list[Facet] = []
    years: list[Facet] = []
    selected: VenturesQuery = VenturesQuery()


class OpenCall(_Frozen):
    """One card on /apply: a programme, event or award taking applications.

    `deadline` is the last day applications are taken; none means the call is
    always open. Whether it is still open is not decided here: that depends on
    the day a visitor reads the page, which the snapshot must not freeze.
    """

    title: str
    text: str = ""
    href: str = "#"
    deadline: date | None = None
    # Ticked `popup`: also shown in the home page popup while it is open.
    popup: bool = False


class ApplyContent(_Frozen):
    """The `/apply` page: every approved call, in Airtable order."""

    calls: list[OpenCall] = []
    # The "our interest form" link; empty when the `apply` table has none.
    interest_url: str = ""


class InvestingTile(ImpactTile):
    """An impact tile of the investing page."""

    # Written with thousands separators ("278,568"), so it is printed the same way.
    grouped: bool = False


class InvestingContent(_Frozen):
    """Everything the investing (Founder One) page renders."""

    seo_title: str
    seo_description: str
    hero_accent: str
    hero_rest: str
    # Escaped HTML; the only markup is <strong>.
    about_paragraphs: list[str]
    about_image: str
    about_image_alt: str
    challenges_headline: str
    challenges: list[str]
    impact_headline: str
    impact: list[InvestingTile]
    impact_image: str
    impact_image_alt: str
    partners_headline: str
    partners: list[Partner]
    links: list[CTA]


class PartnershipNumber(_Frozen):
    """One figure of the build-together page, printed as the editor wrote it."""

    value: str
    label: str


class PartnershipWay(_Frozen):
    """One way to partner: a panel with a photo."""

    title: str
    description: str
    # Empty when the row has no attachment; the panel keeps its dark background.
    image: str = ""
    image_alt: str


class PageFooter(_Frozen):
    """The short footer the build-together design carries instead of the site one."""

    logo_alt: str
    about: str
    address: str
    email: str
    phone: str
    copyright: str


class BuildTogetherContent(_Frozen):
    """Everything the build-together (partnerships) page renders."""

    seo_title: str
    seo_description: str
    headline_lead: str
    headline_accent: str
    lede: str
    # Escaped HTML; the only markup is <strong>.
    body: list[str]
    numbers: list[PartnershipNumber]
    ways_headline: str
    ways: list[PartnershipWay]
    contact_headline: str
    contact_text: str
    contact_cta: str
    contact_href: str
    # The part of `contact_cta` that is rendered as the link.
    contact_email: str
    footer: PageFooter


class Report(_Frozen):
    """One report: a title and its file in each language."""

    title: str
    # The base's choice, lower-cased; what the type filter matches.
    type: str
    type_label: str
    year: str
    # Empty when there is no file in that language.
    url_tr: str
    url_en: str


class ReportType(_Frozen):
    """One choice of the type filter."""

    value: str
    label: str


class ReportsContent(_Frozen):
    """Everything the reports & publications page renders."""

    seo_title: str
    seo_description: str
    headline: str
    intro: list[str]
    empty_message: str
    items: list[Report] = []
    types: list[ReportType] = []
    years: list[str] = []


class ProgramStat(_Frozen):
    """One tile of a program page's "at a glance" row: a counted number and its words."""

    value: float
    decimals: int = 0
    # Written with thousands separators ("1,076"), so it is printed the same way.
    grouped: bool = False
    prefix: str = ""
    suffix: str = ""
    label: str = ""
    text: str = ""


class ProgramCard(_Frozen):
    """One program: a `programs_detailed` row, for /programs and its own page.

    `href` is the program's own site ("discover more"), empty when it has none.
    The three lists are what the filter bar reads. The rest is the program
    page: Airtable's value where the row has one, the committed copy
    (`data/program_details.json`) where it does not, nothing where neither does.
    `body_html` is the overview with `**x**` already turned into highlight spans;
    `partners` are the organisations the row links to, with logo and site.
    """

    slug: str
    name: str
    text: str = ""
    photo: str = ""
    hero: str = ""
    href: str = ""
    sectors: list[str] = []
    targets: list[str] = []
    stages: list[str] = []
    current: bool = True
    body_html: list[str] = []
    stats: list[ProgramStat] = []
    for_who: list[str] = []
    what_happens: list[str] = []
    partners: list[Partner] = []


class ProgramCategory(_Frozen):
    """One tile on /programs — a row of the `programs` table — and its programs."""

    slug: str
    name: str
    description: str = ""
    photo: str = ""
    programs: list[ProgramCard] = []


class ProgramsContent(_Frozen):
    """The `/programs` page."""

    categories: list[ProgramCategory] = []
