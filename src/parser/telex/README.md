# Telex frontend API — research reference

Project: Hírfigyelő  
Evidence date: 2026-12-08  
Status: unofficial, reverse-engineered from downloaded frontend bundles and user-provided HTTP captures. This is not a supported API contract. No live requests were made while compiling this reference.

## Evidence conventions

- **Verified**: successful HTTP response in the supplied tests, for the particular input tested.
- **Source**: observed frontend implementation; live behavior not established.
- **Rejected**: observed HTTP error, not a claim that every possible request fails.
- **Provisional**: inference or implementation choice, not a backend guarantee.

## 1. Endpoint registry

Base URL: `https://telex.hu`. All nine distinct verified paths below returned JSON on GET without supplied authentication or custom headers. Placeholder braces denote path variables.

| Method | Path | Evidence | Purpose |
|---|---|---|---|
| GET | `/api/search` | Verified | Paginated article discovery, text search and filters |
| GET | `/api/articles/{slug}` | Verified | Article, liveblog or liveblog entry |
| GET | `/api/articles/{slug}/version` | Verified | Revision identifier |
| GET | `/api/articles/{id}/items` | Verified | Paginated liveblog documents |
| GET | `/api/search/highlights` | Verified | Array of highlighted article summaries |
| GET | `/api/frontend/init` | Verified | Navigation, site configuration and assets URL |
| GET | `/api/frontend/refresh` | Verified | Dynamic configuration and trending links |
| GET | `/api/index/boxes` | Verified | Homepage sections, groups and boxes |
| GET | `/api/index/mstag/{slug}` | Verified for `belfold` | Category recommendations |
| GET | `/api/articles` | Rejected: 405 | Older discovery method; use search |
| POST | `/api/articles` | Rejected: 403 HTML security block | Do not pursue blocked requests |
| GET | `/api/article/{id}` | Rejected: 405, Allow: OPTIONS | Use slug endpoint |
| GET | `/api/search/articles?limit=5&term={term}` | Rejected: 403, Missing token | Autocomplete; unnecessary for ingestion |

### Other source-discovered paths (not verified)

These are retained for reference, not recommended for automatic probing. Account and subscription operations are deliberately not explored further.

- Article repository: `/api/articles?limit={n}` (optional `filters[parent]`, `filters[flag]=english`); `/api/articles?filters[tag]={slug}`, `filters[mstag]`, `filters[author]`, `filters[flag]` (optional `page`); `/api/articles/facebook/reaction`; `/api/recommended/mstag/all?v={version}` (optional `X-telex-sites` header).
- Search: `/api/search?for={value}`.
- Homepage: `/api/index/boxes/{slug}`, `/api/index/boxes?v={version}`, `/api/index/episodes`, `/api/index/widgets`, `/api/unique/frontpage-podcast-block-position`.
- Content: `/api/docs/{slug}`, `/api/unique/{slug}`, `/api/unique-groups/{id}`, `/api/unique-groups/slug/{slug}`, `/api/minutes?day={day}`, `/api/counter?from={from}&count={count}`, `/api/episodes/{slug}`, `/api/episodes?perPage=4`, `/api/podcasts/public/all`, `/api/impress/staff`, `/api/exchange?currency={currency}&range={range}`, `/api/election`, `/api/election/{value}`, `/api/galleries/{slug}`, `/api/galleries/id/{id}`, `/api/livescore/all/{value}`, `/api/livescore/{sport}/fixtures/{a}/{b}/all/{c}`, `/api/stats/puzzle/{id}?v={version}`.
- Other extracted strings: `/api/functions/get-quiz-token`, `/api/login`, `/api/login/google/check`, `/api/login/otp/verify`, `/api/logout`, `/api/me`, `/api/newsletter/subscribe`, `/api/shop-coupons/{value}`, `/api/subscriptions`, `/api/token/refresh`, `/api/v2/user/info`, `/api/v2/user/token`, `/api/v2/user/update`. These are not verified public read interfaces.
- Additional service bases found in source/runtime config: `https://telex.hu/api-cache` (sports data), `https://tamogatas.telex.hu` (CRM), `https://quiz-service.telex.hu`, election data service. No live validation of these services in this reference.

## 2. Search

`GET /api/search`

| Parameter | Type | Evidence |
|---|---|---|
| `term` | string | Verified |
| `filters` | URL-encoded JSON object | Verified |
| `oldal` | positive integer | Pages 1 and 2 verified |
| `perPage` | positive integer | 5, 30 (backend default), 100 verified; frontend often requests 10 |
| `X-telex-sites` | header | Source: default `telex`, optional pipe-delimited sites; not needed in successful tests |

```bash
curl -fsS -G 'https://telex.hu/api/search' \
  --data-urlencode 'filters={"superTagSlugs":["belfold"],"parentId":["null"]}' \
  --data-urlencode 'perPage=5'
```

Frontend serialization: `n1 -> ha -> Nw -> Dw -> rc`; object values are JSON-stringified, then URL-encoded; top-level arrays become repeated keys, undefined is omitted. Exact byte-level escaping and array-of-filter-object requests are not live verified. Do not double-encode a filter when using a Python HTTP client's `params` argument.

### Filters

| Key | Observed shape | Evidence |
|---|---|---|
| `tagSlugs` | string[] | Verified, multi-value OR demonstrated |
| `superTagSlugs` | string[] | Single value verified; OR likely, not conclusively tested |
| `authorSlugs` | string[] | Single value verified |
| `parentId` | `["null"]` | Verified: 100/100 results had null parents |
| `parentId` | null | Source only, distinct from string-array form |
| `tags` | string[] | Source |
| `superTags` | string[] | Source |
| `superTagSiteSlugs` | string[] | Source |
| `flags` | string[] | Source; `["live"]` returned zero matches, semantics unresolved |
| `and_tags` | string[] | Source |
| `not_tags` | string[] | Source |
| `exact_tags` | string[] | Source |
| `exists_recommendedBoxImage` | boolean | Source |

Date-range filters not discovered. Do not assume sponsorship `dateFrom`/`dateTo` are article filters.

### Search response

Top-level keys: `totalItems`, `totalPages`, `perPage`, `page`, `itemsReturned`, `rss`, `type`, `boxType`, `slug`, `title`, `items`.

Captured archive count: 204,409 then 204,410; 100 per page yielded 2,045 reported pages. A later parentless query yielded 157,928. These are time-dependent observations, not exact concurrent partitions. Deep pagination and maximum page size remain unknown.

Summary documents contain `id`, `type`, `title`, `slug`, `pubDate`, `updatedAt`, `deletedAt`, `version`, `articleAuthors`, `lead`, `mainSuperTag`, `superTags`, `flags`, `live`, `recommendedBoxImage`, `mobileImage43`, `mobileImage11`, `active`, `rank`, `mirroringSites`, `recommender`, `colorClass`, `coverEmbed`, `coverVideo`, `recommendedBoxVideo`, `coverEmbedTitle`, `allowCoverEmbedForClk`, `parent`, `speech`, `originatingSite`, `contentHighlight`, `important`, `tagSlugs`, `resizedRecommendedBoxImage`, `facebookImage`.

Keyword search inserts HTML `<em>` highlighting into titles/teasers and HTML excerpts in `contentHighlight`. The search results are not authoritative unmodified headlines. `rss` provides a relative feed path (e.g. `/rss/archivum?oldal=1&perPage=5&term=Budapest`); RSS access was not tested here.

## 3. Full article and revision

`GET /api/articles/{slug}` returns an article object. Example verified slug: `wizz-air-varadi-jozsef-uj-jaratok-legitarsasag`, ID 211597.

Observed individual article keys:

```
actions active adCount allowCoverEmbedForClk articleAuthors
articleContributors avCode colorClass content contextLead contextTitle
coverEmbed coverEmbedTitle coverImage coverImageSet coverImageText
coverVideo deletedAt facebookImage facebookTitle flags headerType id
lead live livescoreId mainSuperTag minute mirroringSites mobileImage11
mobileImage43 ogDescription originatingSite paragraphCount parent pubDate
rank recommendedBoxImage recommendedBoxVideo recommender relatedArticles
resizedRecommendedBoxImage slug speech subType subtitle superTags tags
title type updatedAt version
```

A liveblog parent also contains `subArticles`. `content` is an HTML string (not necessarily complete rendered editorial content). `tags` contains objects with `id`, `name`, `slug`. `relatedArticles` and `articleContributors` were empty arrays in the conventional sample; nonempty schema not verified. `subType: "N"` observed; meaning unknown. `longform` is present in source but no example retrieved. `liveblog` and `liveblogpost` are verified.

`GET /api/articles/{slug}/version` returns a direct object, e.g. `{"v":1796727521}`. Versions changed during testing, independently of `updatedAt`; they look like Unix-second values but should be treated as opaque revision identifiers for equality/change detection. A revision need not be an editorial text change.

## 4. Liveblogs

- `type: liveblog` identifies parents; `type: liveblogpost` identifies children. `live` is a separate status, false on sampled historical coverage.
- Child `parent` contains numeric `id` and `slug` in observed search and batch responses.
- `GET /api/articles/{id}/items?perPage=30&page=1` uses `page`, not search's `oldal`.
- Response keys: `items`, `itemsReturned`, `page`, `perPage`, `pinnedItems`, `totalItems`, `totalPages`.
- `items[]` wrappers have `type` and `document`. Sample wrapper `type: article`, document `type: liveblogpost`, document `resultType: article`.
- Parent `subArticles` was exactly equal after sorted JSON comparison to the independently fetched first page for parent 200445.
- Both pages retrieved: 30 + 15 = 45 distinct documents, all wrapper type `article`, all with string content, all with parent ID 200445. Page 1 contained 30 `liveblogpost` documents. Page 2 document types were not independently summarized. Pinned items were empty on sampled first page.
- Reuse embedded first page and use its returned `perPage` for subsequent pages. Check returned page number, deduplicate document IDs, retain unhandled wrappers and pinned items separately. Do not assume numeric ID order is chronological.
- Batch representation omits fields such as `articleContributors`, `relatedArticles`, `contextTitle`, `contextLead`, `subtitle`, cover metadata, `ogDescription`, `paragraphCount`; includes `resultType`. Do not overwrite richer same-version records with missing batch fields.
- One compared child's individual HTML contained an additional ad placeholder, otherwise identical. None of the 45 batch documents contained `placeholder-view`. This is sample evidence, not a universal absence guarantee.
- Search `term=percről percre` found parents and children. `parentId:["null"]` excludes children in the tested sample. Use unfiltered discovery too if monitoring newly published children of older parents.
- Observed liveblog tags: `telex-pp`, `percrol-percre` (targeted filter queries not tested).

## 5. Identity, normalization and content

Use source namespace + article ID as provisional database identity; do not identify articles solely by URL or slug. `articleAuthors[].authorId` identifies the author across sampled articles; `articleAuthors[].id` varies per association. Normalize IDs/positions that can be numeric strings (e.g. batch `tags[].id`, `superTags[].id`, author `position`). Main category can repeat in `superTags`. Preserve distinctions between missing, null and empty values where they matter; normalize only for defined downstream use. Store provenance of batch vs individual representations.

Article HTML contains paragraphs, lists, quotations, links and custom elements. Remove known advertising placeholders from analysis text: `content-type=ad`, or `content-type=technical-embed` with code `ad` or `ad?...`. Preserve unknown editorial placeholders and their attributes; do not execute arbitrary embedded HTML or JavaScript. Keep paragraph/list boundaries; compute separate raw and normalized content hashes. Retain original HTML only where permitted. Hashing and text normalization need representative fixture tests.

### Source-discovered custom components

Lazy bundles: `BDID725p.js` (placeholder-view), `BtW34Lc3.js` (oembed), `BMZGhjrg.js` (advanced-image), `BDCIIbyq.js` (general-disclaimer), under `/_nuxt/`. The captured excerpts were incomplete; registry below is not exhaustive.

Direct content types: `technical-embed`, `ad`, `telex-donate`, `longpicture`, `longchapter`, `email-box`, `holdblog`, `factcheck`, `szepkilatas`, and a truncated `preselect...` identifier.

Technical code/domain examples: `gallery` (id), `hatter-video` (src, poster, width, caption), `related-article` (id lookup in article.relatedArticles), `general-disclaimer`, `google-trends` (widgetType, widgetConfig, widgetOptions), `political-capital`, `election-2026-horsehoe`, `valasztas-2022-terkep`, `eb2020-idovonal`, `tokio2020-eremtablazat`, `sport`, `quiz`, `direkt36`.

Promotional codes: `ad`, `tamogatas-24-oras-helyszini-tudositas`, `telex-tamogatas-special`, `telex-likedoboz`, `transtelex-likedoboz`, `hirlevel-feliratkozas`, `hirlevel-promo-doboz`, `hirlevel-feliratkozas-english`, `hirlevel-feliratkozas-dispo`, `hirlevel-feliratkozas-g7`. Classification by purpose is partly inferred. Preserve metadata for unknown embeds rather than silently dropping it.

## 6. Public article URLs and assets

`OA().get(pubDate, category, slug)` in `034.js` constructs a relative path from `sites.getPathBySlug(category.siteSlug || "telex")`, category slug (empty strings omitted), date formatted with `gn.unix(pubDate).format(...)`, and article slug.

Ordinary route: `/:site(after|g7|karakter)?/:mainSuperTag?/:year/:month/:day/:slug`.
Special liveblog route: `/:mainSuperTag/:year/:month/:day/:slug/elo`.

The ordinary path generator does not append `/elo`. Route handler selects a matching category from `superTags` when the current site differs from `mainSuperTag.siteSlug`, otherwise main category. Open Graph URL uses main category and current site domain. Full site configuration (`fr.sites`) and `gn` timezone setup still need source inspection. Europe/Budapest is a reasonable provisional timezone for Hungarian publications but not verified as the frontend runtime's setting. Validate near-midnight and summer-time examples. Do not infer publication paths from `originatingSite` alone.

Assets: `getAssetUrl` removes the first eight characters (`/uploads`) and prefixes frontend `assetsUrl` (`https://assets.telex.hu` in capture); nonempty other paths unchanged, falsy values map to null. For example `/uploads/images/example.jpg` becomes `https://assets.telex.hu/images/example.jpg`. The frontend checks `startsWith('/uploads')`; a stricter client may require `/uploads/`.

English classification: category slug `english` in mainSuperTag or superTags, not general language detection.

## 7. Other verified read endpoints

- `/api/search/highlights`: plain array of article summaries (15 observed); frontend supports `filters` and `term`, only unparameterized request tested. Ranking is not necessarily chronological.
- `/api/index/mstag/belfold`: 10 matching summaries, with `image` and `imageSrcSet`; relative image fields possible. Source method name `getByMSTagWithExcludes`; exclusion logic not verified.
- `/api/index/boxes`: nested section -> groups -> boxes. Box `id` is not article ID; `connectedType=article`, `connectedValue` is article ID string. Section/group/box positions and layout can support homepage prominence analysis. Store observation timestamps and avoid treating `rank` as a known universal prominence score.
- `/api/frontend/init`: `frontendSetup`, `assetsUrl`, `headingMenuItems`, other menus, feature flags, sponsorship and configuration. 22 heading navigation categories observed: `belfold`, `defacto`, `direkt36`, `eletmod`, `ellenorzo`, `eszkombajn`, `foto`, `gasztro`, `gazdasag`, `interju`, `komplex`, `kulfold`, `napirajz`, `nevertek`, `podcast`, `sport`, `szepkilatas`, `techtud`, `ugynokaktak`, `velemeny`, `video`, `zacc`. Not necessarily exhaustive database categories.
- `/api/frontend/refresh`: `componentSetup`, `exchangeRates`, `exchangesRates`, `weatherData`, `floodingData`, `pipStatus`, `trendingTags`. Trending items `{label,url}` can point to articles or tag pages. These are editorial links, not measured popularity data.

## 8. Proposed ingestion strategy and limits

1. Discover recent summaries via search, retain IDs, slugs, types, versions and parent references.
2. Compare with stored versions; fetch new or changed articles by slug. Compare returned IDs and versions, since caches may disagree.
3. For liveblog parents reuse embedded first page, then retrieve remaining pages sequentially. Preserve child relationships and check completeness. Do not rely solely on parent version changes to detect every child edit until tested.
4. Normalize known content, retain provenance and separate hashes. Fetch richer individual representation only when necessary and permitted.
5. Search results are observed in descending publication time for ordinary unfiltered sample; new articles shift page offsets. Use overlap and deduplication, not permanent page-number or ID cursors. Recheck older documents separately if necessary.

HTTP client source: same-origin Nuxt `$fetch`, GET default, default `X-telex-sites: telex`, retry disabled by wrapper; explicit methods exist for other repositories. Caching headers observed include `last-modified`, `age`, `x-cache`, `v-age`, `cf-cache-status`, `stale-if-error: 172800`. No cache freshness guarantee. Do not overwrite a newer stored version with older cached data solely due to retrieval order.

No rate limit, authorization for bulk automated collection, reuse rights, archive completeness, SLA, or long-term stability has been established. Review applicable terms/permissions before collection at scale; minimize requests, honor server restrictions and stop on access denials. Do not try to circumvent security or token requirements. Avoid storing unnecessary author contact information.

## 9. Remaining checks

- Extract `fr.sites` and `gn` initialization; verify timezone and site paths, compare representative public URLs including midnight boundaries.
- Inspect full placeholder component for complete registry and real examples with editorial embeds.
- Inspect nonempty `relatedArticles`, pinned items and non-article liveblog wrappers.
- Verify longform, paginated article content (`?page=` source-confirmed only), multi-site and remaining search filters when necessary.
- Establish historical pagination boundaries, maximum page size and date filters if supported; check permitted usage before archive retrieval.

## Source provenance

User-supplied curl/jq transcripts and frontend extracts in this conversation, initial `034.js` repository and helper snippets, runtime Nuxt config, lazy component extracts and captured JSON responses. This document consolidates observations rather than reproducing copyrighted article text or author contact details. Counts and schema descriptions apply to the observed samples only. It is intentionally focused on news ingestion rather than authenticated account operations.
