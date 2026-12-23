// Mirrors the backend Pydantic models (backend/app/models.py).

export type AccentColor = 'teal' | 'coral' | 'ink';

export interface CTA {
  label: string;
  href: string;
}

export interface SEO {
  title: string;
  description: string;
}

export interface Hero {
  base_text: string;
  rotator_words: string[];
  subhead_pre: string;
  subhead_highlight: string;
  subhead_post: string;
  ctas: CTA[];
  images: string[];
}

export interface ImpactTile {
  count: number;
  decimals?: number;
  prefix?: string;
  suffix?: string;
  label: string;
  desc: string;
  color: AccentColor;
  row: number;
  col: number;
}

export interface WhatWeDoCard {
  href: string;
  image: string;
  lead: string;
  sub: string;
  eyebrow: string;
  text: string;
  color: AccentColor;
}

export interface Fellow {
  year: string;
  name: string;
  university: string;
  department?: string;
  image: string;
  color: AccentColor;
}

export interface Partner {
  name: string;
  logo: string;
  href?: string;
}

export interface Partners {
  headline_pre: string;
  headline_highlight: string;
  sub: string;
  ctas: CTA[];
  featured: Partner;
  logos: Partner[];
}

export interface FooterContact {
  address: string;
  email: string;
  phone: string;
  phone_href: string;
}

export interface Footer {
  newsletter_title: string;
  newsletter_text: string;
  brand_text: string;
  explore_links: CTA[];
  contact: FooterContact;
  copyright: string;
}

export interface HomeContent {
  seo: SEO;
  hero: Hero;
  impact: ImpactTile[];
  impact_image: string;
  what_we_do: WhatWeDoCard[];
  fellows: Fellow[];
  fellows_headline?: string;
  fellows_cta?: CTA;
  partners: Partners;
  footer: Footer;
}

// People (about page) — mirrors backend Person / PeopleContent.
export interface Person {
  first: string;
  last?: string;
  company?: string;
  position?: string;
  university?: string;
  department?: string;
  photo?: string;
  linkedin?: string;
  roles?: string[];
  year?: string;
  color?: string;
}

export interface PeopleContent {
  trustees: Person[];   // Airtable tag "mh"  (Board of Trustees)
  directors: Person[];  // Airtable tag "yk"  (Board of Directors)
  team: Person[];       // Airtable tag "team"
  fellows: Person[];    // Airtable tag "fellow"
  alumni: Person[];     // Airtable tag "alumni"
  challengers: Person[]; // Airtable tag "challenger"
}

export interface AboutMission {
  kicker: string;
  headline: string;
  image: string;
}

export interface AboutWwsStrip {
  label: string;
  headline: string;
  desc: string;
  overlay_color: string;
  image: string;
  href?: string;
}

export interface AboutSectionHead {
  headline: string;
  subheadline: string;
}

export interface AboutCtaBand {
  headline: string;
  text: string;
  cta_label: string;
  cta_href: string;
}

export interface AboutContent {
  seo_title: string;
  seo_description: string;
  hero_html: string;
  about_paragraphs: string[];
  mission: AboutMission;
  story_headline: string;
  story_paragraphs: string[];
  what_we_solve_headline: string;
  what_we_solve_strips: AboutWwsStrip[];
  trustees: AboutSectionHead;
  directors: AboutSectionHead;
  team: AboutSectionHead;
  reports: AboutCtaBand;
  work_with_us: AboutCtaBand;
}

export interface FellowCta {
  label: string;
  href: string;
}

export interface FellowHowBlock {
  label: string;
  paragraphs: string[];
  kicker: string;
}

export interface FellowExpectCard {
  name: string;
  desc: string;
  image: string;
  cap: string;
}

export interface FellowWydItem {
  text: string;
  image: string;
}

export interface FellowContent {
  hero_image: string;
  hero_headline: string;
  hero_headline_html: string;
  hero_cta_primary: FellowCta;
  hero_cta_secondary: FellowCta;
  about_html: string;
  application: FellowHowBlock;
  selection: FellowHowBlock;
  what_to_expect_headline: string;
  what_to_expect: FellowExpectCard[];
  fellows_headline: string;
  fellows_cta: FellowCta;
  alumni_headline: string;
  alumni_headline_html: string;
  alumni_intro: string;
  alumni_label: string;
  alumni_bullets: string[];
  alumni_cta: FellowCta;
  giveback_headline: string;
  giveback_headline_html: string;
  giveback_lead: string;
  giveback_body: string;
  giveback_cta: FellowCta;
  challenger_hero_image: string;
  challenger_hero_headline: string;
  challenger_hero_headline_html: string;
  challenger_paragraphs: string[];
  challenger_cta_primary: FellowCta;
  challenger_cta_secondary: FellowCta;
  challenger_application: FellowHowBlock;
  challenger_selection: FellowHowBlock;
  what_youll_do_headline: string;
  what_youll_do: FellowWydItem[];
  challengers_headline: string;
  challengers_cta: FellowCta;
}

/** One founder on a venture card, as the Airtable `people` rows describe them. */
export interface VentureFounder {
  name: string;
  title: string;
  photo: string;
  linkedin: string;
  /** Cohort, already in the design's form: `’26`. */
  year: string;
}

/** One row of the Airtable `ventures` table, with its links resolved. */
export interface Venture {
  slug: string;
  name: string;
  description: string;
  description_tr: string;
  website: string;
  logo: string;
  logo_white: string;
  year: string;
  sectors: string[];
  sector_slugs: string[];
  programs: string[];
  program_slugs: string[];
  founders: VentureFounder[];
}

/**
 * One card on the founders tab — a `people` row tagged `founder`.
 * Most founders have no venture on the site yet; `venture` is then empty.
 */
export interface FounderCard {
  slug: string;
  name: string;
  year: string;
  photo: string;
  linkedin: string;
  venture: string;
  venture_slug: string;
  /** Their venture's site. Empty means the card is not a link. */
  website: string;
  /** The rest of their `people` row; not printed, but searched. */
  company?: string;
  position?: string;
  university?: string;
  department?: string;
  sectors: string[];
  sector_slugs: string[];
  programs: string[];
  program_slugs: string[];
}

/** One choice in a filter dropdown, with how many ventures it would leave. */
export interface Facet {
  value: string;
  label: string;
  count: number;
}

/** Where the visitor is in the result set. */
export interface PageInfo {
  page: number;
  per_page: number;
  total: number;
  total_pages: number;
  has_prev: boolean;
  has_next: boolean;
}

/** The founders & ventures page. */
export interface VenturesContent {
  seo: SEO;
  headline: string;
  headline_html: string;
  intro: string;
  tab_founders: string;
  tab_ventures: string;
  filter_sector_label: string;
  filter_program_label: string;
  filter_year_label: string;
  filter_all_sectors: string;
  filter_all_programs: string;
  filter_all_years: string;
  reset_label: string;
  search_label: string;
  search_placeholder: string;
  empty_text: string;
  /** Which list `items`/`founders` and `page` describe. */
  kind: 'ventures' | 'founders';
  items: Venture[];
  founders: FounderCard[];
  page: PageInfo;
  sectors: Facet[];
  programs: Facet[];
  years: Facet[];
  selected: { sectors: string[]; programs: string[]; years: string[]; q: string };
}

/** One card on /apply. `deadline` is `YYYY-MM-DD`, or null when always open. */
export interface OpenCall {
  title: string;
  text: string;
  href: string;
  deadline: string | null;
  /** Also shown in the home page popup while it is open. */
  popup: boolean;
}

/** A call rated for one day by `scripts/open-calls.js`. */
export interface RatedCall extends OpenCall {
  state: 'always' | 'open' | 'urgent' | 'closed';
  days: number;
}

export interface ApplyContent {
  calls: OpenCall[];
  interest_url: string;
}

/** An impact tile of /investing — mirrors backend InvestingTile. */
export interface InvestingTile extends ImpactTile {
  /** Written with thousands separators, so printed with them. */
  grouped: boolean;
}

/** The /investing (Founder One) page — mirrors backend InvestingContent. */
export interface InvestingContent {
  seo_title: string;
  seo_description: string;
  hero_accent: string;
  hero_rest: string;
  /** Escaped HTML; the only markup is <strong>. */
  about_paragraphs: string[];
  about_image: string;
  about_image_alt: string;
  challenges_headline: string;
  challenges: string[];
  impact_headline: string;
  impact: InvestingTile[];
  impact_image: string;
  impact_image_alt: string;
  partners_headline: string;
  partners: Partner[];
  links: CTA[];
}

/** One report; a url is empty when there is no file in that language. */
export interface Report {
  title: string;
  /** Lower-cased; what the type filter matches. */
  type: string;
  type_label: string;
  year: string;
  url_tr: string;
  url_en: string;
}

/** The /reports-publications page — mirrors backend ReportsContent. */
export interface ReportsContent {
  seo_title: string;
  seo_description: string;
  headline: string;
  intro: string[];
  empty_message: string;
  items: Report[];
  types: { value: string; label: string }[];
  years: string[];
}

/** The /build-together page — mirrors backend BuildTogetherContent. */
export interface BuildTogetherContent {
  seo_title: string;
  seo_description: string;
  headline_lead: string;
  headline_accent: string;
  lede: string;
  /** Escaped HTML; the only markup is <strong>. */
  body: string[];
  numbers: { value: string; label: string }[];
  ways_headline: string;
  /** `image` is empty when a way has no picture yet. */
  ways: { title: string; description: string; image: string; image_alt: string }[];
  contact_headline: string;
  contact_text: string;
  contact_cta: string;
  contact_href: string;
  /** The part of `contact_cta` to draw as the link; empty links the whole sentence. */
  contact_email: string;
  footer: { logo_alt: string; about: string; address: string; email: string; phone: string; copyright: string };
}

/** One program card on /programs. `href` is empty when it has no site of its own. */
/** One tile of a program page's "at a glance" row. */
export interface ProgramStat {
  value: number;
  decimals: number;
  /** Written with thousands separators, so printed with them. */
  grouped: boolean;
  prefix: string;
  suffix: string;
  label: string;
  text: string;
}

export interface ProgramCard {
  slug: string;
  name: string;
  text: string;
  /** The small variant, for cards. */
  photo: string;
  /** The full-size variant, for the program's own page. */
  hero: string;
  href: string;
  sectors: string[];
  targets: string[];
  stages: string[];
  current: boolean;
  /** Overview paragraphs as HTML, `**x**` already turned into highlight spans. */
  body_html: string[];
  stats: ProgramStat[];
  for_who: string[];
  what_happens: string[];
  /** The organisations the program links to, with logo and site. */
  partners: Partner[];
}

/** One tile on /programs and its programs. */
export interface ProgramCategory {
  slug: string;
  name: string;
  description: string;
  photo: string;
  programs: ProgramCard[];
}

export interface ProgramsContent {
  categories: ProgramCategory[];
}
