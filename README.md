# IDO Help System

> **TASK-2026-00301** — Custom Frappe app that transforms ERPNext's default Help Article system into a `docs.frappe.io`-style documentation portal with IDO branding.

---

## Overview

Frappe ships a built-in `Help Article` DocType, but its web rendering is the old portal list view (Beginner pills, paginated "More" buttons, no proper sidebar). This app replaces that with a modern 3-page documentation portal:

| URL | What renders |
|---|---|
| `/help` | Landing page — 3-column responsive grid of all 14 categories |
| `/kb/<category>` | Category page — sidebar of all categories + flat article list |
| `/kb/<category>/<article>` | Article page — sidebar + content + auto-generated TOC |

The app ships with **168 pre-imported Help Articles across 14 Help Categories** as fixtures, plus a standalone scraper script (`scripts/ido_docs_builder.py`) that can fetch and re-brand new docs from `docs.frappe.io`.

---

## Features

- **168 articles / 14 categories** pre-loaded via fixtures
- **Modern 3-page UI** — landing grid, category list, article page with TOC
- **Mobile responsive** — collapses to single column on small screens
- **ERPNext → IDO smart rebranding** — preserves code blocks, URLs, Python imports, and DocType names
- **Clean integration** — uses Frappe's `override_doctype_class` and `before_request` hooks; no Frappe core files modified
- **Navbar wiring** — "Documentation" link in Help dropdown points to local `/help`

---

## نظرة عامة (بالعربي)

ده Frappe app مخصّص بياخد نظام `Help Article` الافتراضي بتاع Frappe ويحوّله لـ documentation portal على شكل `docs.frappe.io` بـ branding بتاع IDO.

الـ app بيوفّر 3 صفحات:

- `/help` — صفحة هبوط فيها كل الـ categories في Grid (3 أعمدة).
- `/kb/<category>` — صفحة category فيها كل المقالات بتاعتها في list نضيف.
- `/kb/<category>/<article>` — صفحة المقال بـ sidebar على الشمال و TOC على اليمين.

بييجي معاه 168 مقال + 14 category جاهزين كـ fixtures، وكمان scraper standalone يقدر يجيب docs جديدة من `docs.frappe.io`.

---

## Installation

```bash
# 1. Get the app
cd ~/frappe-bench
bench get-app https://github.com/Ido-app/ido_help_system

# 2. Install on your site (this also loads the 168 articles + 14 categories from fixtures)
bench --site yoursite.local install-app ido_help_system

# 3. Run migrations to make sure fixtures synced
bench --site yoursite.local migrate

# 4. Restart bench — required for the before_request hook to take effect
# In your bench start terminal: Ctrl+C, then:
bench start
```

After restart, open:

- `http://yoursite.local:8000/help` — landing page
- `http://yoursite.local:8000/kb/accounting` — category page
- `http://yoursite.local:8000/kb/accounting/sales-invoice` — article page

---

## Architecture

```
ido_help_system/ido_help_system/
├── hooks.py                              # registers overrides, before_request, fixtures
├── overrides/
│   ├── help_article.py                   # IDOHelpArticle(HelpArticle) — injects all_categories
│   └── help_routes.py                    # kb_category_intercept — rewrites /kb/<cat>
├── templates/pages/
│   ├── help.{py,html}                    # /help landing page
│   └── search_help.py                    # /search_help (jinja escape fix)
├── www/
│   └── kb_category.{py,html}             # /kb_category template page (target of rewrite)
├── website/doctype/help_article/templates/
│   └── help_article.html                 # overrides Frappe's article template
├── scripts/
│   └── ido_docs_builder.py               # scraper: docs.frappe.io → JSON → bench import
└── fixtures/
    ├── help_category.json                # 14 published categories
    └── help_article.json                 # 168 published articles
```

### Why the `before_request` hook?

Frappe core's `apps/frappe/frappe/hooks.py` registers `/kb/<category> → Help Article` as a `website_route_rule`, and Frappe app load order puts `frappe` before any user app — so `website_route_rules` can't win. The `kb_category_intercept` middleware mutates `request.path` to `/kb_category` before route resolution, which makes Frappe's renderer find our template page instead. Article URLs (`/kb/<cat>/<slug>`) have a different path shape (2 segments after `/kb/`) and are not matched, so they continue to render through `IDOHelpArticle`.

---

## Adding more docs

Use the bundled scraper:

```bash
# 1. Scrape & convert (run on any machine with internet — needs requests + beautifulsoup4)
cd ~/frappe-bench/apps/ido_help_system/ido_help_system/scripts
python3 ido_docs_builder.py scrape

# This produces ido_help_articles.json
```

Then import via `bench --site yoursite.local console`:

```python
exec(open("ido_docs_builder.py").read())
import_to_frappe("ido_help_articles.json")  # dry run first
import_to_frappe("ido_help_articles.json", dry_run=False)
```

The scraper applies smart `ERPNext → IDO` replacement that **preserves**:

- Code blocks (``` ``` and `` `inline` ``)
- URLs containing `erpnext.com`
- Python imports (`from erpnext ...`, `import erpnext`)
- DocType names like `ERPNext Settings`, `ERPNext Integrations`

---

## Author

**Mohamed Othman** — OFOQ
Supervised by **Abdulrahman Kamel**
Task: `TASK-2026-00301`

---

## License

MIT
