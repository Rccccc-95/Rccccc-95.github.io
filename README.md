# Chao Ren · 任超 — Academic homepage

A bilingual, accessible static academic website. English is the default. Chinese is under `/zh/`. The site includes a searchable bibliography, year, research area, type and authorship filters, individual and complete BibTeX downloads, responsive navigation, and printable pages. Content is rendered as HTML and remains readable without JavaScript. Fonts, styles, publication data and figures are served locally. The visitor map uses a local, borderless base map and a public aggregate counter.

## Publish on GitHub Pages

The workflow in `.github/workflows/pages.yml` builds, validates, and deploys on a push to `main`.

1. In **Settings → Pages → Build and deployment**, choose **GitHub Actions** as the source.
2. Open **Actions → Build and deploy academic homepage** and run the workflow if it has not already run.
3. The English homepage will be `https://rccccc-95.github.io/`; Chinese is `https://rccccc-95.github.io/zh/`.

Private repositories require a GitHub plan that supports private-repository Pages. Changing repository visibility is not necessary if that feature is available. Never expose a private repository simply to enable hosting without reviewing its history and contents.

Generated pages are also committed at the repository root, so an existing branch-based Pages configuration (`main` / root) continues to work. For ongoing content maintenance, use the Actions workflow: it builds from the JSON data and publishes only `_site/`. The `_site/` deployment excludes source files and migration notes.

## Local build

Requires Python 3.10+ only; no package installation is needed.

```sh
python3 scripts/build.py
python3 scripts/validate.py
python3 -m http.server 8000 --directory _site
```

## Update content / 内容维护

- `data/profile.json`: English and Chinese biography, news dates in YYYY-MM or YYYY format, five coordinated research themes and related studies, public project summaries, career and education with mentors, awards, detailed academic service and teaching, recruitment, and news. Service groups use `items`; timeline entries use `mentors` and `mentorLabel`. Only public academic information is included.
- `data/publications.json`: One shared bibliography for both languages. Edit titles, authors, venue, year, DOI, URL, and topic tags here. `selected: true` includes a paper on the homepage; `selectedOrder` sets its position. The current selection has nine first-author papers plus the co-first-authored Nature Reviews Electrical Engineering review.
- `data/selected-paper-notes.json` contains short English and Chinese research notes keyed by publication ID. Keep them in sync with the selected articles.
- `data/paper-images.json`: Paper and author-presentation figure thumbnails, bilingual alt text, precise source identifiers, and credit links for homepage selected papers. Full publication lists remain compact.
- `assets/brand-mark.png`: CR monogram with an orbital motif.
- `assets/observation.svg` is the previous illustration. The masthead now uses `assets/remote-sensing.svg`, a schematic of a satellite looking at a synthetic topographic surface. It represents no measured location.
- `assets/fonts/` includes the Noto Sans CJK subsets used by the profile. English headings use Lora and body text uses Lato. Fonts and licenses are included locally.
- `assets/portrait.jpg`: Portrait from the current UCAS profile.
- `assets/site.css`: Layout and typography.
- `assets/site.js`: Optional enhancements for navigation, publication filters, citation copying and print layouts. The five masthead links open topic-filtered bibliographies. A short mouse hover previews record details, service lists, paper notes, metrics and citations. Click an arrow to keep a preview visible. Escape dismisses temporary previews. Native controls also support keyboard and touch input.
- `scripts/build.py`: HTML, BibTeX, metadata, sitemap, and legacy URL generation.

中文内容在 `data/profile.json` 的 `zh` 部分，英文内容在 `en` 部分。论文只需维护一份 `data/publications.json`，两种语言同步生成。更新后提交到 `main`，Actions 将重新构建并发布。

To refresh the committed root HTML for branch-based deployment, run `python3 scripts/sync_root.py` after building. Actions-based deployment does not require that step.

## Bibliography conventions

- `type`: `journal`, `conference`, or `preprint`.
- `topics`: any of `aerospace`, `quantum`, `federated`, `foundation`, `energy`, `trustworthy`, `communications`. A paper can have multiple relevant themes.
- `firstAuthor`, `coFirstAuthor` and `correspondingAuthor` flag documented roles for Chao Ren. The first-author filter includes equal first authorship. A paper can match both first and corresponding. The other-author filter covers remaining records. Use `?authorship=first`, `?authorship=corresponding` or `?authorship=other` to share a filtered list.
- `yearBasis: "acceptance"`: clearly marks an acceptance year where the final journal issue year was not verified.
- `urlLabel: "Scholar search"`: denotes a title search rather than a verified publisher link.
- `note` / `noteZh`: bilingual status or authorship notes, including early-access/issue-year differences.
- `arxivUrl`: links an available manuscript without duplicating a journal record. Unpublished arXiv manuscripts use `type: "preprint"` and are visibly identified.
- `firstAuthor` / `coFirstAuthor`: verified author roles; `equalContributionAuthors` records co-first authorship.

The December 2026 revision contains 83 records, including 10 preprints and 20 arXiv manuscript links. To refresh local Chinese font subsets after content edits, run `python3 scripts/subset_fonts.py` on a maintenance system with FontTools and Noto Sans CJK installed; the normal build requires no font tooling.

The bibliography was reconciled in December 2026 with the former homepage, proceedings, publisher records, author repositories, and institutional sources. Google Scholar could not be read directly during this update; this website does **not** automatically scrape or synchronize Scholar. The supplied Scholar profile remains prominently linked. See `data/PUBLICATIONS_NOTES.md` for source corrections and limitations. Unverified submission records are not presented as published papers.

The profile follows the newer UCAS information for the 2026 AIRCAS appointment and career dates. English wording is translated from that Chinese profile. Older source pages remain recoverable from Git history; former URL paths redirect to the corresponding new sections.

## Representative papers and figures

The ten representative papers follow the author’s updated ranking. The tree-regularized interpretable deep-learning paper occupies the former ESQFL position. The original GAN-based missing-data assessment paper remains in the selection, and ESQFL remains in the full bibliography. All ten selected papers have attributed figures from papers or explicitly identified author presentations. The tree-regularization thumbnail is Fig. 2 from the author-supplied manuscript. Presentation images are not labelled as verified journal figure numbers. QFEVAL’s overview figure was extracted from the author-supplied article PDF; only the small figure is published, not the uploaded document.

The public profile excludes private referee contacts, financial amounts, research-resource quotas, sensitive strategic-project details, commercial customer or deployment details, and original uploaded documents. The two public contact emails are configured in `scripts/build.py`.


## Journal metrics and mentor honors

`data/journal-metrics.json` maps journal venues to year-labelled Journal Impact Factors, JCR quartiles, and linked sources. Values use the 2025 statistical year and 2026 JCR release. These are journal-level metrics applied consistently to all articles in the same venue, not historical metrics from each paper’s publication year. Conference papers and preprints are marked not applicable. Where a source provides only a summary quartile, the disclosure states that it does not list subject categories.

JCR quartiles for CSEE Journal of Power and Energy Systems, Energy Conversion and Economics, and IET Energy Systems Integration remain explicitly unverified. Do not replace them with SJR/CiteScore quartiles or infer a category from an unlabeled table. The Protection and Control of Modern Power Systems data year is transparently mapped from an institutional table labelled by its 2026 release year.

`data/mentor-fellows.json` stores confirmed professional Fellow honors and official source links. Missing entries are not an assertion that a mentor has no such honor. Do not confuse Senior Member, postdoctoral or research-fellow employment with society Fellowship.

The blue visual theme is defined in `assets/site.css`. Chinese typography remains sans serif, and public descriptions emphasize specific research topics and experience while avoiding unnecessary promotional counts or claims.

## Visitor map

The four content pages share the [statistics API](https://renchao-visitor-counts.ganfandiyiming.chatgpt.site/v1/visits). Counting began on 9 December 2026. The original 32 visits are included once. Every HTML page includes the most recent validated aggregation available at build time. The timestamp under “As of” distinguishes this copy from a successful live synchronization. For visitors unable to connect to the counter, the country totals and the city map work from the same origin as the homepage. The browser can also read a newer copy from `visitor-summary.json` or keep a more recent public total in tab session storage. No visitor ID or individual history is stored.

`scripts/counter_snapshot.py` reads the public totals and the last deployed summary during GitHub Actions builds. Local and pull request builds use `data/visitor-baseline.json`. The Pages workflow checks for changes every 15 minutes and only republishes scheduled builds when figures changed. GitHub may delay scheduled runs or suspend them after 60 days of repository inactivity. These checks are read-only requests. If a network blocks the write endpoint, page views on that network can be missing from the totals.

The left column reports country totals, with Hong Kong, Macao and Taiwan included under China. The right column shows only visits with a province, city or regional estimate. Country centroids are never substituted for missing local positions. The map and the location list show the same subtotals, which can add up to less than the country totals. The map uses the Robinson projection and a local SVG. See `assets/visitor-atlas-sources.txt` for the geographic source.

On 21 December 2026 we removed the repeat-visit interval. Every visible page load, reload and restoration from browser history sends one count request. The footer reads the API when it becomes visible, every three seconds while in view, on return to the tab and after reconnecting. A cross-tab notification also triggers a read when supported. Polling backs off on repeated failures and returns to the normal interval after recovery. These GET requests do not increment the count. The status displays the last successful sync in local time. Privacy signals, blocked requests and network errors can prevent counting. Only aggregate totals and approximate place information are retained in the statistics database. Locations are based on IP estimates rounded to 0.1 degree and can reflect a network gateway. Full IP addresses, event logs and visitor identifiers are not stored in the database.

For counted views, the browser contacts [GeoJS](https://www.geojs.io/docs/v1/endpoints/geo/) without cookies or referrer to estimate its province and city. As with any direct connection, the service sees the network IP. Only the country code, province, city and rounded coordinates are included in the POST body. The counter checks the country against its own edge and filters invalid data. Estimates that fail or take over three seconds, and page views that end before lookup completes, still trigger a country-only submission. See the [GeoJS privacy policy](https://www.geojs.io/privacy/).
