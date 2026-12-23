# orkidethai.com
A website created by Tony Le for Orkide Thai Restaurang Tranemo, a family-owned restaurant.

## About
The restaurant previously had a website that was subpar. Tony took it upon himself to learn web development and create a new, improved website for the owners with updated information. The redesigned site is built using raw HTML, CSS, and JavaScript and is hosted on a custom domain. The goal was to replace the poorly made third-party solution with a mobile-friendly, customizable design that enhances user experience and accessibility.

[Visit the Website](https://www.orkidethai.com/)

## How it is built

GitHub Pages builds the site with Jekyll straight from `main`, so there is no
build step before pushing. Plain HTML pages are copied as they are. Pages that
start with `---` front matter are rendered by Jekyll. Folders starting with an
underscore (`_data`, `_includes`, `_tools`, `_print`) are never published, and
`_config.yml` keeps repo-only files such as this README off the site.

## Where things live

- `_data/menu.yml`: the takeaway menu and the lunch buffet (prices, times,
  buffet contents). The single source for `/takeaway/`, `/lunch/` and their
  English versions under `/en/`.
- `_data/menu_en.yml`: the English for every menu text, keyed by the Swedish
  text. `_data/i18n.yml`: the rest of the page texts in both languages.
- `_includes/`: the shared top bar, contact/map ending, photo grid and the
  takeaway menu layout.
- `_data/closure.yml`: dates and texts for a temporary closing. Shown under the
  top bar on every page until the reopening time, and given to Google.
- `menu.css`: styles for the takeaway and lunch pages. `style.css`: the rest.
- `pdfs/Orkide_Thai_Meny.pdf`: the printed takeaway menu.
- `_print/`: posters and signs, drawn in code. See `_print/README.md`.

## Preview

```
_tools/preview.sh
```

Serves the site at http://localhost:4000 with GitHub's own Pages build image
(needs podman). Stop it with Ctrl+C. If a change does not show up after a
reload, restart it.

## When the restaurant sends a new menu PDF

1. Check the page order. The page starting with FÖRRÄTTER must be first;
   printer PDFs have arrived with the pages swapped. Fix with
   `mutool clean -gg -z in.pdf out.pdf 2,1`.
2. Set the PDF title to "Takeaway-meny - Orkidé Thai" (Google shows it as the
   search result title).
3. Update the changed prices in `_data/menu.yml` and add English for any new
   text to `_data/menu_en.yml`, then run `python3 _tools/check_menu.py`. It
   compares every price with the PDF and lists any text missing its English.
