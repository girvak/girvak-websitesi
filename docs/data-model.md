# Data model

The product has **one** table of its own. Everything a visitor reads comes from
Airtable and is never written by this system.

Related: [architecture/overview.md](architecture/overview.md).

---

## Ownership at a glance

| Noun | Source of truth | Written by |
|---|---|---|
| `ContentFragment` | Airtable base (6 tables) | content editors, in Airtable |
| `MediaAsset` | disk mirror of an Airtable attachment | backend, on first read |
| page content (`HomeContent`, …) | derived from fragments at request time | nobody — computed |
| `NewsletterSubscriber` | PostgreSQL | the public newsletter form |

There is no user account, no role, and no per-visitor row. Every content
response is identical for every visitor, which is why the HTML and the JSON may
be cached (`overview.md`, *Caching*).

---

## Airtable (read-only source)

The base is a **fragment store**, not a normalised schema: one row is one
labelled piece of content. The backend maps fragments onto typed page models.
The base's shape is fixed by what editors already use — this system adapts to
it, it does not migrate it.

Tables: `home`, `about`, `fellow`, `partner`, `people`, `icons` — plus the
record tables `ventures`, `sectors`, `programs`, `programs_detailed` and `applications` (below).

`ContentFragment` (one Airtable row):

| Field | Meaning |
|---|---|
| `name` | the fragment key (`index_hero_title`, `about_mission_text`, …). Stable; the mapping is keyed on it |
| text | the visible copy |
| hover text | secondary copy where a design element has two states |
| attachments | images / logos / icons for that fragment |
| tags | on `people`: `mh`, `yk`, `team`, `fellow`, `alumni`, `challlenger`, `founder` — decides which page a person appears on |
| `dynamic` | checkbox the backend can tick so editors see which rows the live site actually reads |

MUST NOT: a fragment `name` renamed in Airtable without the matching mapping
change in `modules/content/` — the page silently falls back to its seed value.

Field lookups are case-insensitive with aliases, because editors rename columns.

### `ventures` — a record table, not a fragment store

The exception to everything above. A row here is **a company**, not a labelled
piece of copy, and it links out to three other tables:

| Field | Meaning |
|---|---|
| `name` | the venture |
| `logo (renkli)` / `logo (beyaz)` | colour and white logo. Mirrored at original size, so alpha survives |
| `description (en)` / `description (tr)` | the blurb. Written as a predicate — *"is a consultancy…"* — so it renders after the name, never alone |
| `websitesi` | often a bare host (`yummate.co`); the mapping adds the scheme |
| `sectors` | link to `sectors` — the first filter facet |
| `program` | lookup of `programs_detailed` — the second filter facet |
| `people` | link to `people` — the founders shown on the card |
| `onay` | the publish gate. An unticked row is a draft and never renders |

Links arrive as Airtable record ids, so `modules/content/ventures.py` reads
`AirtableRecord` directly rather than through `Fragments`, which keeps only
fields. Ids are resolved to labels and slugs during mapping: **no `rec…` id ever
reaches the browser.**

### `programs` and `programs_detailed` — the `/programs` page

`programs` holds the three categories (`Name`, `description`, `photo`): one tile
each, drawn in the design's order — entrepreneurship support, development,
talent — whatever order Airtable returns them in.

`programs_detailed` holds the programs. A row shows under the category its
`programs` link names, when `onay` is ticked; one with no category (Fellow,
Challenger) is not on this page. The card reads `name (en)`, `text`, `photo`
and `discover more` (the program's own site; without it the card is not a
link). The filter bar reads `sectors` (link to `sectors`), `target group` and
`stage` (multi-selects) and `current/past`; a dropdown with fewer than two
choices is left off. Current programs come before past ones, which are dimmed.

**A program's own page** (`/programs/<slug>`, the slug being the name lowercased
with dashes) is made from the same row, from the design's "TSKB Co-Venture"
page. Each block takes the row's value when it has one, the committed copy in
`backend/src/girvak/modules/content/data/program_details.json` (keyed by slug)
when it does not, and is left out when neither has anything:

| Block | Airtable column | Without it |
|---|---|---|
| Card on /programs | `text` — the short promotional line | — |
| Headline, photo band | `name (en)`, `photo` (shown full size) | — |
| Text over the photo | `program overview` — one paragraph per line, `**x**` highlights | committed copy, else no text over the photo |
| Four counted boxes | `data1`…`data4` (see below) | committed copy, else no band |
| "for who" | `for who` — one item per line | committed copy, else the row's `target group`, `stage` and sectors |
| "what happens" | `what happens` — one item per line | committed copy, else no row |
| "partners with purpose" | `partner` — link(s) to the `partner` table; logo and site come from there | committed partner name looked up in the partner table, else no row |
| Arrow links | founders and ventures: `/founders-ventures?program=<slug>`; "discover more": `discover more`, else `/apply` for an open program | — |

A `dataN` cell is two parts: the **first line** is the figure and its words,
every line after it is the sentence that opens when the box is hovered. The
figure is read as written — `27 ventures`, `1,076 total applicants` (printed
with its comma), `100% employment rate`, `50+ events`, `12–85 age range`,
`20,000 TL monthly scholarship`, `Since 2016` — and counts up from zero when it
scrolls into view. A box needs a number in its first line; one without is
skipped. The second line may be left out (`15 young talents a year`). Boxes are
coloured teal, coral, ink, teal in order.

`current/past` = past gives the closed look (a "past program" kicker, a grey
photo and no `/apply` link). Only `tskb-co-venture` has committed copy today.

### `founderone` — the `/investing` page

Fragments read by `name`: `founderone_about_headline` (words in `**…**`, else
those before the first comma, are accented), `founderone_about_text` (text and
photo), `founderone_challenges_headline` / `_text` (one challenge per line),
`founderone_impact_headline` (text and photo) and `founderone_impact_1…9` (first
line the figure, second the label, `hover text` the description; tiles are laid
out in number order). The partners shown are named in the seed, their logo and
link come from the `partner` table. Optional rows editors may add:
`founderone_partners_headline` and `founderone_link_1…` (`text`, `link`), which
replace the three seed links.

### `worktogether` — the `/build-together` page

Fragments read by `name`: `worktogether_about_headline` (words in `**…**`, else
the last one, are accented), `worktogether_about_text` (first paragraph is the
lede), `worktogether_numbers_1…` (the figure, then its label on the next line),
`worktogether_ways_1…` (`text` title, `description`, photo) and
`worktogether_contact_headline` / `_text` / `_cta` (`text`, `link`). The footer's
address, e-mail and phone come from the home page's footer.

### `reports` — the `/reports-publications` page

One row per report: `name`, `url_tr`, `url_eng`, `type` (`annual report`,
`impact`, `insight`) and `year`. A row with no file in either language is not
shown. Newest year first; undated rows last. The page's headline and intro are
the committed seed (`data/reports.json`).

### `applications` — the open calls on `/apply`

The "our interest form" link under the cards is separate: the `link` of
`apply_nomatch_text` in the `apply` table. The page's other words are not read
from that table.

Also a record table: one row is one call (programme, event, award).

| Field | Meaning |
|---|---|
| `headline` | the card's title |
| `text` | the card's one-line description |
| `link` | where "apply" goes — usually an Airtable, Google or partner form |
| `deadline` | last day applications are taken. **Empty means always open**: the card comes first and turns red on hover (the Fellow Program) |
| `onay` | the publish gate. An unticked row is a draft and never renders |
| `popup` | also show the call in the home page popup, for as long as it is open. Ticked calls sit side by side, three at a time on a wide screen and one on a phone; any more slide in (arrows, swipe, or by themselves every 5 s), never scroll. It opens on every arrival at the site from outside (new visit, any device), not on a reload nor when moving back to the home page within the site; nothing is stored in the browser |

The API returns the approved rows in Airtable order with the deadline as a
date. Open, closing soon (seven days or fewer) and closed are worked out by the
page on every request, in İstanbul time (`frontend/src/scripts/open-calls.js`),
so a snapshot never keeps a call open past its deadline. The base's
`Deadline Passed?` formula is not read. A closed call stays on the page, greyed
out and last. There is no seed of calls: an outage with no snapshot shows an
empty grid rather than stale deadlines.

### Founders are people, not venture links

The founders tab is `people` rows tagged **`founder`** and ticked **`onay`** —
the tag is the same mechanism as `mh`, `yk`, `fellow` and `alumni`, and `onay`
is the publish gate this one group is held to. The venture link is extra
information (which company they built), never what decides who is a founder.

MUST NOT: building the founders list from `ventures.people`. Only ~33 of ~180
founders have a published venture, so the link would hide the great majority of
them. A founder's programme likewise comes from `people.program`, which every
founder row carries, and not from their venture, which most do not have.

The company printed under a founder's name comes from their own
**`people.ventures`** link, resolved against the published ventures; the card
links to that venture's `websitesi`. A founder with no published venture falls
back to the free-text **`people.organisation`** for the name and gets no link.

`people.ventures` and `ventures.people` are the two sides of one Airtable link
and agree row for row; the founders tab reads the person's side, because that is
the side it is about.

MUST NOT: mirroring every `people` photo for this page. Only the founder-tagged
rows plus anyone an approved venture credits are fetched — a couple of hundred
out of a table in the thousands.

There is **no seed list of ventures or founders**. A source outage with no
snapshot shows the page's empty state rather than a stale directory of real
people and companies.

---

## Page content (derived, not stored)

Computed per request from fragments, cached as a snapshot (`overview.md`).
These are Pydantic models, not tables.

- `HomeContent` — SEO, hero (rotating words, images), impact tiles, "what we do"
  cards, fellow spotlight, partners, footer
- `AboutContent` — mission, strip, section heads, CTA band
- `FellowContent` — CTA, "how it works" blocks, expectation cards, "what you do" items
- `PeopleContent` — people grouped by tag: trustees, directors, fellows
- `Partners` — logos, ordered, featured flag
- `ApplyContent` — the open calls, undated: the page rates them per request
- `VenturesContent` — one page of one tab of the founders & ventures directory,
  plus facets covering both. Both whole lists are the snapshot; the tab, filter
  and page number are applied to it per request, so a page-3 visit reads
  Airtable exactly as often as a page-1 visit (never, within a TTL)

Each has a committed **seed** (the JSON that ships in the repo). A missing or
empty Airtable table keeps the seed value for that section, so the base can be
filled incrementally and a base outage never blanks the site.

---

## `MediaAsset` — mirrored attachment

Airtable attachment URLs expire within hours; a page that hands them to the
browser starts serving 403s the next day.

- Key: Airtable `attachment_id` — stable and immutable
- Stored: on disk under the media directory, filename `<attachment_id>_<size>.<ext>`.
  Portraits (the `large` rendition of a PNG or JPEG) are converted to WebP at
  quality 85 — `<attachment_id>_large.webp`, about 25 KB against 225 KB as PNG.
  Logos (`orig`) and vectors keep their own format and exact bytes. An image
  Pillow cannot read is kept as it arrived, never dropped
- Served: `/media/<filename>`, immutable cache headers
- Written: once, on first read of a fragment that carries the attachment

MUST NOT: a database column holding image bytes. MUST NOT: the expiring Airtable
URL in a response the browser will keep.

---

## `NewsletterSubscriber` — the only table we own

PostgreSQL. Written by `POST /v1/newsletter`.

| Column | Type | Notes |
|---|---|---|
| `id` | `uuid` PK | `gen_random_uuid()`; never exposed to the client |
| `email` | `text` | unique (case-folded); the duplicate is a `409`, not a second row |
| `created_at` | `timestamptz` | UTC |
| `updated_at` | `timestamptz` | UTC |

Personal data: the email address, and nothing else. Retention and erasure are
`docs/security.md` once that file's trigger fires.

MUST NOT: a `name`, `source`, or `consent_text` column before the form collects it.
