# NexChem rebranding implementation report

Date: 14 December 2026. Repository: `D:\WORK\nextchem\Nexchem`. Baseline: `3be0f9996369713703c0c003087f82145502c243` (`added the name`).

## Brochure update requested (15 December 2026)

The owner subsequently requested that the linked brochure also be updated. The two-page PDF now uses the approved NexChem logo and current name, website/contact links, an independently decoded QR for `https://nexchem.pk/`, and the four previously approved branded adhesive illustrations. Lahore Chemical House's separate vector logo/name, the printed phone numbers and addresses, and all product/technical text remain intact. A small note identifies packaging images as illustrations. The original unverified 2010 founding-date attribution was removed from the current brand introduction rather than attributed to NexChem.

The obsolete email references were replaced with the verified website contact page, without inventing a mailbox. Legacy text operators, logo paths, QR image and an entire off-page old brochure layout were removed natively; pages were not rasterized. Original design attribution remains in PDF metadata, while the document title, subject and keywords identify NexChem. Both Poppler-rendered pages passed visual review, including original lab text and cover lettering. Independent comparison preserved all 185 unchanged text spans with exact text, styling and coordinates; the LCH logo and every pixel outside authorized edit regions are identical to the original. Old QR/screenshot resources are absent and all five PDF links use approved destinations. The public filename/URL remains unchanged for existing links. Website links now say “Download Brochure” / “Read company brochure,” and PDFs use `Cache-Control: no-cache` to support updated content at stable URLs. Earlier historical-brochure exceptions below describe the original 14 December phase and are superseded by this update.

## Publication authorized (15 December 2026)

The owner subsequently requested that the live website be updated and explicitly requested use of its connected GitHub repository. Hostinger's deployment dashboard confirms `IQXIntelligenceQuotient/Nexchem`, branch `main`, with `3be0f999` as the previous completed release. Automatic deployment was off, so this release is prepared for a normal GitHub push followed by an explicit Hostinger redeploy. Earlier statements below that work was local/uncommitted describe the 14 December implementation phase.

The Git connection deploys repository maintenance files alongside public pages. A pre-release status check found the old SEO Markdown report publicly accessible, while Git metadata was already blocked by the host. Root `.htaccess` now returns 404 for HTTP requests to `scripts/`, `.better-design/` and root `NEXCHEM-*.md` maintenance documents; these files remain available in GitHub and to server-side tools. Public page/asset routes and the existing host security configuration remain intact. Live deployment status and external checks must be verified after publication.

## Follow-up: copyright and product imagery (14 December 2026)

The later user request identified a duplicated copyright year and requested NexChem logos throughout product imagery. These follow-up changes are also local and uncommitted. The numbered sections below record the earlier rebranding phase; their test/diff counts and unchanged-image statements describe that phase. The current results are recorded here.

- Fixed the duplicate year at its cause: the shared script now replaces the year text instead of appending it. Removed 18 duplicate inline year writers. Each of the ten pages has one source-readable `2026` fallback and one shared dynamic update. The FAQ footer now names NexChem while retaining the separate designer attribution and vendor licence notices.
- Regenerated 20 product/hero images with the approved logo reference using 20 separate built-in image-generation edits: six lubricant cards, four adhesive cards, six solvent packaging/detail images and four product heroes. Original containers, product identities and existing illustrative caveats were preserved. No new technical claims or slogans were introduced. Original image files remain intact.
- Saved all 20 final WebP masters inside `assets/img/branded-products/` with descriptive content-hashed names. They total 669,452 bytes. Added seven responsive hero/thumbnail variants totaling 30,156 bytes. The generated source PNGs remain at their original Codex generation locations.
- Integrated the images into the three product catalogues, all six solvent dialog views, homepage thumbnails, the homepage hero and relevant Open Graph images. Added descriptive logo-aware alternatives and updated the image sitemap to 34 entries, with titles/captions for every new primary image. All 20 primary URLs are indexed in that file.
- Updated the responsive-image pipeline to read the new canonical mapping and preserve branded sources on later asset builds. The optimization scanner skips the already optimized branded masters. Rebuilt the shared JavaScript with the existing pinned esbuild command and refreshed all affected script content hashes.
- Full final prompt set, input/output mappings, generated source paths, dimensions, hashes and encoding records: [scripts/product-image-generation.json](scripts/product-image-generation.json). The same manifest records the seven active responsive variants. Approved company logo files and non-product imagery were retained.
- Final verifier: **3,403 assertions passed, zero errors**, with the existing unused `bg-dots.png` warning. Coverage includes 20 branded masters, seven declared responsive variants, all six preview mappings, 582 local references, ten JSON-LD blocks, 217 image elements, 235 CSS URLs, 31 external/inline JavaScript syntax checks and 17 HTTP routes. Catalogue specifications, form fields and contact destinations remain checked against the original Git baseline; only declared image replacements are allowed.
- Browser checks: all ten pages at 390, 768 and 1440 pixels passed (30 page/viewport checks). Each footer showed one correct year and NexChem name; all source-backed images finished loading; no horizontal overflow, uncaught JavaScript errors or failed local requests remained. A preliminary image probe ran during a slider source swap; waiting for the active image to complete resolved the test timing issue without a product-code change.
- All 22 follow-up functional checks passed: mobile menu/submenu/Escape, contact validation/draft, both product quotation forms, product preselection, solvent filtering/no-results, the six branded preview modes, dialog focus restoration and both company anchors. Drafts were intercepted; no messages were sent.
- Independent visual review covered all 20 final assets and 20 mobile/desktop screenshots of heroes, product grids and footers. No new serious branding, clipping or layout issue was found. Better Design remained quota-blocked; direct DOM/browser/visual evidence was used, with no Better Design validation claimed.

The historical joint brochure still requires an approved replacement, as documented below. Nothing has been staged, committed, pushed or deployed. Deploy the matching HTML, updated JavaScript, new WebP masters/responsive variants and image sitemap together so caches cannot retain the old product visuals or year-writing bundle.

## 1. Status and inspected scope

The ten current website pages consistently use **NexChem** in public company copy, metadata, structured data and branded enquiry drafts. Lahore Chemical House (LCH) remains a separate named entity. The approved logo artwork remains unchanged.

Implementation is local and uncommitted. Nothing was pushed to GitHub or deployed to Hostinger. The historical joint brochure still contains the previous identity and requires an approved replacement; this report does not claim that document has been rebranded.

Inspected the 403 existing tracked repository files: ten HTML pages, 373 asset files, public SEO/configuration files, PHP, Python build utilities and three existing Markdown documents. Asset review covered 294 raster images, seven SVG files and both pages of the sole PDF. Text/configuration searches included HTML, PHP, JavaScript, CSS, JSON, XML, TXT, Markdown, Python, SVG, `.htaccess` and `.gitattributes`; raster metadata and EXIF were checked separately.

The older files directly in `D:\WORK\nextchem` and the sibling React rollback project are separate versions outside this Git repository. They were left untouched. Git history was not rewritten.

## 2. Architecture, root cause and implementation choices

The deployed version is a static HTML website enhanced by shared JavaScript. Python utilities optimize images/fonts, build shared assets and update content hashes. There is no application package manifest, database, administrative application, authentication system or first-party API implementation in this repository.

Legacy identity remained in independently maintained company profiles, footer social links, metadata, discovery files and old documents. The active header/footer logo and favicon already use approved NexChem artwork. A complete text-only replacement would have produced duplicate company names, attributed historical dates to the new identity, changed account handles and broken old profile links.

The repair therefore preserves the existing architecture, typography, colours, layout, catalogue and routes. Current sentences were rewritten in context. Static HTML remains the source of public brand content, so crawlers receive readable pages without JavaScript. No runtime brand-injection mechanism, framework migration, new slogan, certification or new dependency was introduced. The verifier centralizes the expected brand and production origin for regression checking.

## 3. Files changed

| Paths | Changes |
| --- | --- |
| `index.html` | Current company names/profile copy, NexChem spelling, metadata/schema, logo alternatives, historical brochure label and footer social destinations. New profile links use `about.html#panel-nexchem`. |
| `about.html` | Context-aware company introduction, title/description/schema, distinct NexChem/LCH profiles, descriptive logo alternatives, primary profile anchor plus old anchor compatibility. Removed the historical founding-date attribution from current company copy. |
| `contact.html` | Brand spelling in metadata/schema, headings, map title, logo alternatives and footer; preserved all contact details and form behaviour. |
| `faq.html` | Brand spelling, metadata/schema, logo alternatives, copyright and historical brochure label. |
| `Industrial-Solvents.html` | Brand spelling, metadata/schema, 36 product enquiry/SDS draft greetings, dynamic-copy baseline and refreshed `solvents.js` content hash. Product specifications remain unchanged. |
| `Industrial-Lubricants.html` | Brand spelling, metadata/schema, logos, brochure/footer references; retained all six product options and quotation behaviour. |
| `Industrial-Adhesives.html` | Brand spelling, metadata/schema and four direct product enquiry greetings; preserved the separate direct pricing/TDS WhatsApp destination. |
| `industry.html`, `Quality-Policy.html`, `Testing-Facility.html` | Consistent brand spelling, metadata/schema, logo alternatives, brochure labels, social links and copyright. |
| `assets/js/solvents.js` | Both generated media-note sentences now say NexChem. The directly loaded file has cache version `b8211438dd06`. |
| `humans.txt`, `llms.txt` | Official name and current company explanation, with LCH separately identified and the existing production URLs preserved. |
| `site.webmanifest` | `name` and `short_name` are NexChem; icon points to the existing approved 64 × 64 WebP favicon, matching its declared format and size. |
| `.htaccess` | Exact-path 301 redirect from the retired logo URL to the approved optimized logo. Existing caching and compression directives remain intact. |
| `assets/img/ISL.png` | Removed the obsolete, unreferenced logo after checking source, styles, scripts, mappings and documents for dependencies. |
| `NEXCHEM-PAGE-COPY.md` | Refreshed the six-page copy export directly from final HTML, including exact metadata and current profile/brochure wording. |
| `NEXCHEM-SEO-AUDIT.md` | Current brand spelling and dated implementation context; original research and document evidence explicitly marked historical. |
| `NEXCHEM-PERFORMANCE.md` | Current brand spelling. Existing build instructions preserved. |
| `scripts/verify-rebranding.py` (new) | Repeatable, read-only source/runtime verification using the Python standard library and installed Node for JavaScript syntax checks. |
| `NEXCHEM-REBRANDING-REPORT.md` (new) | This implementation, verification and deployment record. |

`robots.txt`, all three XML sitemaps, image mappings, CSS, bundled vendor scripts and PHP were inspected and require no brand replacement. Their established routes/content remain unchanged.

## 4. Replacement inventory

- Corrected 179 original `Nexchem` occurrences across the ten HTML sources, covering visible copy, attributes, metadata/schema and encoded enquiry greetings. The initial non-HTML pass corrected another 120 original occurrences before the copy-document reconciliation.
- Removed all current ISL/Industrial Solution Leaders company-name prose from public HTML. The baseline contained 15 legacy-name text occurrences, including the About page title, and five further metadata-value occurrences; final current page copy and metadata contain none.
- Reused existing header destinations for 18 footer Facebook/Instagram links. Removed nine legacy Twitter links because no approved current account was present. Account ownership was not newly established by this task.
- Updated 40 already-branded static WhatsApp draft greetings while preserving every telephone destination, product and document request.
- Kept 12 brochure links at their established URL, labelled as historical. New profile links use `#panel-nexchem`; the existing `#panel-isl` target remains on the profile header.
- Removed one obsolete logo file; no approved artwork was redrawn or recompressed.

## 5. Database, contacts and integrations

No database changes were made: no database schema, SQL, database connection or dynamic content store exists in the inspected application source. No authentication/access-control logic was changed.

All phone/email destinations and form fields, validation attributes and product options were compared with the committed baseline. Existing distinct WhatsApp destinations remain intact, including `923328737406`, `923344478886` and `923328603325`. The existing `info@nexchem.pk.com` contact address was preserved rather than guessed or silently changed.

The active contact and quotation forms prepare WhatsApp drafts. The unused `contact.php` retains its pre-existing placeholder recipient; it is not represented as a verified mail service. Search and newsletter placeholders were preserved and are not represented as newly completed integrations. No email or WhatsApp message was sent during testing.

## 6. SEO, AEO and entity consistency

All ten routes retain readable static HTML, one H1, body content, internal links, descriptive image attributes and page-specific SEO metadata before JavaScript runs. Page titles, meta descriptions, Open Graph names/titles/descriptions and the existing JSON-LD graphs use NexChem. Existing Organization, WebSite and page entity identifiers remain on `https://nexchem.pk/`.

The About metadata now describes NexChem directly instead of presenting the new brand as an umbrella for duplicate legacy names. Existing FAQ and product explanations were retained with consistent company spelling. `llms.txt`, `humans.txt` and manifest naming agree with current website copy. There is no promise of rankings or AI citations.

Canonical URLs, all ten established page paths/casing and sitemap inventories remain unchanged. `robots.txt` still permits public crawling and lists the sitemap index, page sitemap and image sitemap. The image sitemap retains its correct image namespace and 31 entries pointing to existing images.

The retired logo redirect uses the documented Apache `RedirectMatch` directive in `.htaccess`; see [Apache mod_alias documentation](https://httpd.apache.org/docs/2.4/mod/mod_alias.html#redirectmatch). It is an implementation pending server validation, not a tested Hostinger redirect.

## 7. Visual assets and historical document exception

The approved dark/light NexChem logos, optimized variants, N-shield favicon and existing Open Graph images were inspected and retained unchanged. The approved wordmark uses uppercase artwork; visible HTML company-name text uses NexChem. Other suppliers' logos/product labels are unrelated entities and were preserved. LCH artwork remains separate.

`assets/img/ISL.png` was the only obsolete standalone logo. It had no source dependencies and no optimized counterpart. Its old URL now has a configured 301 destination to `assets/img/optimized/logo-dark-bf59f9b151.webp` for existing external references.

**Approved replacement required:** `assets/img/ISL-LCH Brochure.pdf` contains legacy logo/name, website/email/social details and historical company prose. It also contains LCH identity, contact information and technical/legal claims. No approved NexChem brochure exists in the repository. Its bytes, metadata and URL were preserved to avoid falsely relabelling or altering a historical joint document. Website links now state “Historical Brochure” or “Read historical brochure.”

## 8. Tests actually executed

| Check | Result |
| --- | --- |
| `python scripts/verify-rebranding.py --http-base http://127.0.0.1:4173` | PASS: 2,995 assertions, zero errors; one pre-existing CSS warning. |
| Static pages and HTTP | Ten content-rich HTML pages and 17 page/discovery HTTP routes passed. |
| Local references | 577 HTML/metadata/manifest/sitemap references checked, including paths, fragments and CSS/JS content hashes. |
| Structured data and discovery | Ten JSON-LD blocks and all XML/manifest files parsed; canonical/domain, sitemap inventory, image namespace and image targets checked. |
| Images and CSS | 217 HTML image elements have alt attributes and positive dimensions; 235 CSS URL references checked. |
| JavaScript syntax | 49 external/inline JavaScript sources checked with Node. |
| Responsive browser run | All ten routes rendered at 390, 768 and 1440 pixels: 30 page/viewport checks, HTTP 200, no horizontal overflow, uncaught JavaScript errors, console errors or failed local requests. |
| Runtime images | All rendered source-backed images loaded. The closed solvent dialog's preview intentionally has no source until a product is opened; its image loaded in the functional test. |
| Functional/browser checks | 22 checks passed: mobile menu/submenu/state/Escape, both profile anchors, contact required/email validation and draft, both quotation forms, lubricant product preselection, solvent filtering/no-results, dialog copy/view/image, Escape and focus restoration. |
| Accessibility regression | Existing form labels/validation, navigation states, keyboard dismissal, focus restoration, image alternatives and responsive wrapping checked. This is not a new full WCAG certification. |
| Rendered visual review | Nine screenshots covering About hero, About profiles and home company cards at three widths reviewed. No critical or serious new branding, clipping or spacing issue found. |
| Whitespace | `git diff --check` passed. |

Better Design's design/principle/review/comprehension/spacing calls returned a monthly quota error, including the spacing request supplied with actual rendered DOM measurements. No Better Design score or validation is claimed; direct browser/DOM and screenshot checks were used instead.

External embeds were isolated from the deterministic browser run. External social-account ownership, map service availability and actual message delivery were not tested. PHP and Apache are not installed locally, so PHP mail execution and `.htaccess` runtime processing were not tested. No `npm install`, `npm run dev` or `npm run build` is claimed: this preserved static repository has no `package.json`. Its local preview ran with Python's HTTP server, and the existing asset-version utility was executed successfully. No CSS/bundle rebuild was needed for the two directly loaded JavaScript copy edits.

## 9. Individually reviewed remaining references and risks

| Reference | Reason retained |
| --- | --- |
| Historical PDF filename/content and its 12 HTML links | Original joint document and established URL; visible links disclose historical status. Requires an approved new document for complete asset-level rebranding. |
| `about.html` profile header `id="panel-isl"` | Existing inbound fragment compatibility. No legacy company name is displayed. |
| `.htaccess` old logo path | Permanent compatibility redirect; no obsolete logo is served from the source package. Validate on the hosting server and purge stale CDN copies after deployment. |
| `NEXCHEM-PAGE-COPY.md` and `NEXCHEM-SEO-AUDIT.md` | Fourteen intentional historical/document/compatibility references before this report, each identified as evidence or an existing technical path. Historical domain/email evidence is not a current customer contact. |
| `scripts/verify-rebranding.py` | Legacy-name detector and compatibility-anchor assertions intentionally contain the strings they test for. |
| This report and Git history | Audit evidence and unchanged version history, not current public brand copy. |
| Existing `/Nexchem` Instagram handle and lowercase `nexchem.pk` domains/emails | Technical destinations, preserved independently of company-name spelling. |

No unintended legacy brand remains in current public HTML prose, metadata or JSON-LD. Repository searches also reviewed spelling variants such as Industrial Leader Solution, Industrial Leaders Solution, Industrial Solutions Leaders, ISL Chemicals and Nex Chem. The historical brochure is the only remaining legacy-named source asset.

The sole verifier warning is the existing unused CSS reference to missing `assets/img/bg-dots.png`. It predates this change and caused no failed local request in the rendered checks. Existing distinct contact routes, the unusual contact email, PHP recipient placeholder and newsletter/search placeholders were not changed without evidence of their intended replacement.

## 10. Git diff and deployment requirements

The final tracked diff contains 19 affected paths: 18 modified text/configuration files and one deleted obsolete image, with 683 inserted and 474 deleted text lines. Two additional files are new and untracked until an authorized commit: the 349-line verifier and this report. Much of the documentation diff refreshes an old six-page copy export to match the actual HTML. No changes are staged, committed, pushed or deployed.

When deployment is explicitly authorized, publish this static repository's website files at the existing Hostinger document root; do not publish the sibling React rollback project. Include `.htaccess`, the updated manifest, both the new `solvents.js` and its matching HTML content-hash URL, and all unchanged required assets. Remove the obsolete standalone logo from the server and verify its old URL returns 301 to the approved logo. Clear the hosting/CDN cache for changed pages and the retired logo.

Validate the ten page sources, canonical URLs, current metadata and enquiry drafts on the actual server, and recheck the `.htaccess` redirect under Hostinger's Apache-compatible runtime. Keep the historical brochure labelled until an approved replacement is provided. Repository reports/build utilities are maintenance files, not customer landing pages; exclude them and `.git` from the public upload.

To repeat local verification from the repository:

```powershell
python -m http.server 4173 --bind 127.0.0.1
```

In a second terminal:

```powershell
python scripts/verify-rebranding.py --baseline-ref 3be0f9996369713703c0c003087f82145502c243 --http-base http://127.0.0.1:4173
git diff --check
```
