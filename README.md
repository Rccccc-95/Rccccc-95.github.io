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

- `data/profile.json`: English and Chinese biography, research themes/contributions, public project summaries, career and education with mentors, awards, detailed academic service and teaching, recruitment, and news. Service groups use `items`; timeline entries use `mentors` and `mentorLabel`. Only public academic information is included.
- `data/publications.json`: One shared bibliography for both languages. Edit titles, authors, venue, year, DOI, URL, and topic tags here. `selected: true` includes a paper on the homepage; `selectedOrder` sets its position. The current selection has nine first-author papers plus the co-first-authored Nature Reviews Electrical Engineering review.
- `data/selected-paper-notes.json` contains short English and Chinese research notes keyed by publication ID. Keep them in sync with the selected articles.
- `data/paper-images.json`: Paper and author-presentation figure thumbnails, bilingual alt text, precise source identifiers, and credit links for homepage selected papers. Full publication lists remain compact.
- `assets/brand-mark.png`: CR monogram with an orbital motif.
- `assets/observation.svg` is the previous illustration. The masthead now uses `assets/remote-sensing.svg`, a schematic of a satellite looking at a synthetic topographic surface. It represents no measured location.
- `assets/fonts/` includes the Noto Sans CJK subsets used by the profile. English headings use Lora and body text uses Lato. Fonts and licenses are included locally.
- `assets/portrait.jpg`: Portrait from the current UCAS profile.
- `assets/site.css`: Layout and typography.
- `assets/site.js`: Optional enhancements for navigation, publication filters, citation copying and print layouts. The three masthead links open topic-filtered bibliographies. A short mouse hover previews record details, service lists, paper notes, metrics and citations. Click an arrow to keep a preview visible. Escape dismisses temporary previews. Native controls also support keyboard and touch input.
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

English and Chinese versions of both pages share the [aggregate API](https://renchao-visitor-counts.ganfandiyiming.chatgpt.site/v1/visits) configured in `data/visitor-map.json`. Counting began on 9 December 2026. The 18 December migration preserved 32 historical counts, including initial setup visits. The service adds these counts once to the new totals. A dated snapshot in the HTML remains available when JavaScript or the counter cannot load.

The counter estimates the region from network geolocation and stores only the running total for each region. The database contains no IP addresses or visit logs. China includes Hong Kong, Macao and Taiwan. The Robinson map uses representative points for groups, with no political borders, flags or individual locations. Marker radius and color track relative visit counts, with matching list colors. See `assets/visitor-atlas-sources.txt` for the source and optional regeneration steps.

Each visible page reads the totals. Only the production homepage origin can record a visit through the browser. A successful count saves one timestamp in local storage to limit repeat counts across tabs and languages for 30 minutes. If storage is unavailable or the browser requests Do Not Track or Global Privacy Control, the page only reads totals. While the map is visible it refreshes every two minutes without adding a visit. VPNs, shared networks, privacy settings and blocked requests affect these estimates. They do not measure unique people.
