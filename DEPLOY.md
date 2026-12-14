# Deploying the tradition sections

The site is plain static HTML: no build step, no dependencies. The new work lives
in six folders of this repository.

| Folder | Public host | What it is |
| --- | --- | --- |
| `apologetics/` | `apologetics.rootedapp.space` | Hub: method, origins, canon |
| `catholic/` | `catholic.rootedapp.space` | Protestant / Catholic comparison |
| `judaism/` | `judaism.rootedapp.space` | Tanakh, Talmud, Midrash |
| `islam/` | `islam.rootedapp.space` | Qur'an reader (114 suras), Tawrat, Zabur, Injil, Scrolls |
| `bahai/` | `bahai.rootedapp.space` | Kitáb-i-Aqdas, Báb, Bayán, ʻAbdu'l-Bahá |
| `lds/` | `llt.rootedapp.space/lds/`, or copied into `lds-rootedapp` | Book of Mormon reader, D&C, Pearl of Great Price, doctrine comparisons |

The live `lds.rootedapp.space` is the separate `lds-rootedapp` project. The `lds/` folder here is the
same material in this style: serve it at `llt.rootedapp.space/lds/`, or copy the folder into that
repository at its root. Its pages link back to `https://lds.rootedapp.space/` for the full library.

The live deployment today is the path form, on the same GitHub Pages site that already serves
`llt.rootedapp.space` (the repository root, `main` branch, `CNAME` = `llt.rootedapp.space`):

- `https://llt.rootedapp.space/apologetics/` — hub
- `https://llt.rootedapp.space/catholic/`, `/judaism/`, `/islam/`, `/bahai/`, `/lds/`

Links inside a section are **relative** (`canon.html`, `assets/compare.css`). Links between
sections are **root-absolute** (`/islam/`, `/apologetics/method.html`). Canonical URLs point at the
path form so search engines index pages that exist. This works on the live site now, and it also
works behind the subdomain router, which passes any known section path through unchanged.

## Option 1 — paths on llt.rootedapp.space (live now)

Push the folders to the `main` branch that publishes `llt.rootedapp.space`. Nothing else
to do: `llt.rootedapp.space/catholic/` and the other five paths serve from the repository.
This is the current live address for every section.

## Option 2 — real subdomains

1. Keep this repository as the single Cloudflare Pages project.
2. Add each hostname as a Custom domain on the Pages project, in the Cloudflare
   dashboard: Workers &amp; Pages → your project → Custom domains → Set up a domain.
   Add `apologetics`, `catholic`, `judaism`, `islam`, `bahai` under `rootedapp.space`.
   Do **not** add `lds` here — that host is served by the separate `lds-rootedapp` project.
3. Put `cloudflare-worker/subdomain-router.js` in place as the Pages function
   `_worker.js` (the file must be at the root of the deployed output), or deploy it as a
   Worker with a static-assets binding named `ASSETS` and a route for the five hostnames.
4. Redeploy. `https://catholic.rootedapp.space/` then serves `/catholic/index.html`,
   and `https://catholic.rootedapp.space/compare-tobit.html` serves
   `/catholic/compare-tobit.html`. Assets resolve because each folder carries its own
   `assets/compare.css` and `assets/compare.js`. Cross-section links (`/islam/`) pass through
   the router unchanged, because every section folder sits at the root of the repository.

DNS is the one step that cannot be done from this repository: the five hostnames must be added in
Cloudflare (DNS record plus a custom domain on the Pages project). Until that happens, the path
form above is the live entry point, and every card and cross-link uses it.

## Button on rootedapp.space

The main site `rootedapp.space` is deployed from a different repository
(`github.com/Mattjhagen/Rooted_Daily`), so the button has to be added there. The text below is the
change to make in that repository's landing page, in the top bar next to “Read Bible”.
Add it in the top bar next to the existing “Read Bible” link (same classes and inline style as that link):

```html
<a href="https://apologetics.rootedapp.space/explore.html" class="btn btn-secondary" style="padding: 0.6rem 1.2rem; font-size: 0.9rem; border-radius: 10px;">Explore Faiths</a>
```

Or in the hero button row, beside “Open Web Reader”:

```html
<a href="https://apologetics.rootedapp.space/explore.html" class="btn btn-secondary">Explore the Faiths</a>
```

Target page: `apologetics.rootedapp.space/explore.html` — the faith picker. It links to the five subdomain
landing pages (`catholic`, `judaism`, `islam`, `bahai`, `lds`) and to the Bible reader.

## Content sources and licences

- **Bible (Protestant column):** Living Legacy Translation in `json/llt/`.
- **Catholic column:** Douay-Rheims, Challoner revision 1899. Public domain.
- **Qur'an:** Marmaduke Pickthall, *The Meaning of the Glorious Koran* (1930). Public domain.
  Sura metadata from Tanzil.net (CC BY 3.0). See `data/quran/SOURCE.md`.
- **Book of Mormon:** 1830 first edition, Project Gutenberg eBook #17. Public domain.
  See `data/bom/`.
- **Deuterocanon, Talmud, midrash, LDS and Baháʼí sources:** short quotations with citation on
  each page; each page ends with a sources block.

## Housekeeping

```bash
sh scripts/sync_sections.sh        # copy shared CSS/JS into every section
python3 scripts/check_sections.py  # links, ids, footnote markers, head tags
python3 scripts/build_quran.py     # regenerate the 114 sura pages
python3 scripts/build_bom.py       # regenerate the 15 Book of Mormon pages
```

Edit the design in `shared/compare.css` and `shared/compare.js`, then run the sync script.
Do not edit the copies in `<section>/assets/`.
