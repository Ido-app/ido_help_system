#!/usr/bin/env python3
"""
================================================================
  IDO Documentation Builder
  Task: TASK-2026-00301
  Purpose: Scrape ERPNext docs → Replace branding → Import to Frappe
  Author: Mohamed Othman · OFOQ
================================================================

USAGE (2 steps):

  STEP 1 — Scrape & Convert (run on ANY machine with internet):
    $ pip install requests beautifulsoup4
    $ python3 ido_docs_builder.py scrape

    This creates: ido_help_articles.json

  STEP 2 — Import to Frappe (run in bench console):
    $ cd ~/frappe-bench
    $ bench --site mysite.local console
    >>> exec(open('/path/to/ido_docs_builder.py').read())
    >>> import_to_frappe('/path/to/ido_help_articles.json')

================================================================
"""

import json
import re
import sys
import os
import time
from pathlib import Path
from datetime import datetime

# ================================================================
# CONFIG
# ================================================================

BASE_URL = "https://docs.frappe.io/erpnext"

# All modules and their articles from the official ERPNext docs TOC.
# Structure: { category_name: [list of (title, url_slug)] }
DOC_STRUCTURE = {
    "Introduction": [
        ("Introduction", "introduction"),
        ("Why should businesses use an ERP?", "why-ERP"),
        ("Do I Need an ERP?", "do-i-need-an-erp"),
        ("Open Source", "open-source"),
        ("Concepts and Terms", "concepts-and-terms"),
        ("Getting Started", "getting-started-with-erpnext"),
    ],
    "Setup": [
        ("Setting Up", "setting-up"),
        ("Company Setup", "company-setup"),
        ("System Settings", "system-settings"),
        ("Global Defaults", "global-defaults"),
        ("Session Defaults", "session-defaults"),
        ("Domain Settings", "domain-settings"),
        ("Set Language", "set-language"),
        ("Show or Hide Modules", "show-hide-modules"),
    ],
    "Data Management": [
        ("Data Import", "data-import"),
        ("Data Export", "data-export"),
        ("Chart Of Accounts Importer", "chart-of-accounts-importer"),
        ("Downloading Backups", "download-backup"),
        ("Bulk Update", "bulk-update"),
        ("Bulk Rename", "bulk-rename"),
    ],
    "Users and Permissions": [
        ("Adding Users", "adding-users"),
        ("Role Based Permissions", "role-based-permissions"),
        ("User Permissions", "user-permissions"),
        ("Administrator", "administrator"),
        ("Sharing", "sharing"),
        ("Role and Role Profile", "role-and-role-profile"),
    ],
    "Accounting": [
        ("Accounting Overview", "accounting/introduction"),
        ("Chart Of Accounts", "chart-of-accounts"),
        ("Sales Invoice", "sales-invoice"),
        ("Purchase Invoice", "purchase-invoice"),
        ("Payment Entry", "payment-entry"),
        ("Payment Reconciliation", "payment-reconciliation"),
        ("Journal Entry", "journal-entry"),
        ("Credit Note", "credit-note"),
        ("Debit Note", "debit-note"),
        ("Opening Balance in Accounts", "opening-balance"),
        ("Fiscal Year", "fiscal-year"),
        ("Accounting Period", "accounting-period"),
        ("Period Closing Voucher", "period-closing-voucher"),
        ("Cost Center", "cost-center"),
        ("Budget", "budget"),
        ("Tax Category", "tax-category"),
        ("Tax Rule", "tax-rule"),
        ("Item Tax Template", "item-tax-template"),
        ("Sales Taxes and Charges Template", "sales-taxes-and-charges-template"),
        ("Purchase Taxes and Charges Template", "purchase-taxes-and-charges-template"),
        ("Tax Withholding Category", "tax-withholding-category"),
        ("Finance Book", "finance-book"),
        ("Accounting Dimensions", "accounting-dimensions"),
        ("Currency", "currency"),
        ("Currency Exchange", "currency-exchange"),
        ("Multi Currency Accounting", "multi-currency-accounting"),
        ("Exchange Rate Revaluation", "exchange-rate-revaluation"),
        ("Bank Account", "bank-account"),
        ("Bank Reconciliation", "bank-reconciliation"),
        ("Bank Guarantee", "bank-guarantee"),
        ("Payment Request", "payment-request"),
        ("Payment Order", "payment-order"),
        ("Payment Terms", "payment-terms"),
        ("Payment Terms Template", "payment-terms-template"),
        ("Advance Payment Entry", "advance-payment-entry"),
        ("Deferred Revenue", "deferred-revenue"),
        ("Deferred Expense", "deferred-expense"),
        ("Subscription", "subscription"),
        ("Subscription Plan", "subscription-plan"),
        ("Shareholder Management", "shareholder-management"),
        ("Accounts Settings", "accounts-settings"),
        ("Accounting Reports", "accounting-reports"),
        ("General Ledger", "general-ledger"),
    ],
    "Selling": [
        ("Selling Introduction", "selling/introduction"),
        ("Customer", "customer"),
        ("Customer Group", "customer-group"),
        ("Quotation", "quotation"),
        ("Sales Order", "sales-order"),
        ("Blanket Order", "blanket-order"),
        ("Selling Settings", "selling-settings"),
        ("Brand", "brand"),
        ("Sales Partner", "sales-partner"),
        ("Sales Person", "sales-person"),
        ("Shipping Rule", "shipping-rule"),
        ("Pricing Rule", "pricing-rule"),
        ("Product Bundle", "product-bundle"),
    ],
    "Buying": [
        ("Buying Introduction", "buying/introduction"),
        ("Supplier", "supplier"),
        ("Supplier Group", "supplier-group"),
        ("Purchase Order", "purchase-order"),
        ("Request for Quotation", "request-for-quotation"),
        ("Material Request", "material-request"),
        ("Supplier Scorecard", "supplier-scorecard"),
        ("Buying Settings", "buying-settings"),
    ],
    "Inventory (Stock)": [
        ("Stock Introduction", "stock/introduction"),
        ("Item", "item"),
        ("Item Group", "item-group"),
        ("Item Price", "item-price"),
        ("Item Codification", "item-codification"),
        ("Warehouse", "warehouse"),
        ("Stock Entry", "stock-entry"),
        ("Purchase Receipt", "purchase-receipt"),
        ("Delivery Note", "delivery-note"),
        ("Stock Reconciliation", "stock-reconciliation"),
        ("Batch", "batch"),
        ("Serial Number", "serial-no"),
        ("Stock Level Report", "stock-level-report"),
        ("Packing Slip", "packing-slip"),
        ("Quality Inspection", "quality-inspection"),
        ("Stock Settings", "stock-settings"),
    ],
    "HR & Payroll": [
        ("HR Introduction", "human-resources/introduction"),
        ("Employee", "employee"),
        ("Employee Group", "employee-group"),
        ("Department", "department"),
        ("Designation", "designation"),
        ("Employment Type", "employment-type"),
        ("Branch", "branch"),
        ("Leave Management", "leave-management"),
        ("Leave Type", "leave-type"),
        ("Leave Period", "leave-period"),
        ("Leave Policy", "leave-policy"),
        ("Leave Application", "leave-application"),
        ("Leave Allocation", "leave-allocation"),
        ("Leave Block List", "leave-block-list"),
        ("Attendance", "attendance"),
        ("Auto Attendance", "auto-attendance"),
        ("Shift Management", "shift-management"),
        ("Salary Component", "salary-component"),
        ("Salary Structure", "salary-structure"),
        ("Salary Structure Assignment", "salary-structure-assignment"),
        ("Payroll Entry", "payroll-entry"),
        ("Salary Slip", "salary-slip"),
        ("Additional Salary", "additional-salary"),
        ("Retention Bonus", "retention-bonus"),
        ("Employee Benefit Application", "employee-benefit-application"),
        ("Expense Claim", "expense-claim"),
        ("Expense Claim Type", "expense-claim-type"),
        ("Employee Advance", "employee-advance"),
        ("Appraisal", "appraisal"),
        ("Training Event", "training-event"),
        ("Training Program", "training-program"),
        ("Training Result", "training-result"),
    ],
    "CRM": [
        ("CRM Introduction", "crm/introduction"),
        ("Lead", "lead"),
        ("Opportunity", "opportunity"),
        ("Contact", "contact"),
        ("Communication", "communication"),
        ("Appointment", "appointment-booking"),
        ("Newsletter", "newsletter"),
        ("Email Group", "email-group"),
        ("Campaign", "campaign"),
        ("CRM Settings", "crm-settings"),
    ],
    "Manufacturing": [
        ("Manufacturing Introduction", "manufacturing/introduction"),
        ("Bill of Materials", "bill-of-materials"),
        ("Work Order", "work-order"),
        ("Production Plan", "production-plan"),
        ("Workstation", "workstation"),
        ("Operation", "operation"),
        ("Routing", "routing"),
        ("Manufacturing Settings", "manufacturing-settings"),
        ("Job Card", "job-card"),
    ],
    "Projects": [
        ("Project", "project"),
        ("Tasks", "task"),
        ("Timesheet", "timesheet"),
        ("Activity Type", "activity-type"),
        ("Activity Cost", "activity-cost"),
        ("Project Reports", "project-reports"),
    ],
    "Assets": [
        ("Asset", "asset"),
        ("Asset Category", "asset-category"),
        ("Asset Movement", "asset-movement"),
        ("Asset Maintenance", "asset-maintenance"),
        ("Asset Depreciation", "asset-depreciation"),
        ("Asset Value Adjustment", "asset-value-adjustment"),
        ("Asset Reports", "asset-reports"),
    ],
    "Printing & Branding": [
        ("Print Format", "print-format"),
        ("Print Settings", "print-settings"),
        ("Print Style", "print-style"),
        ("Letter Head", "letter-head"),
        ("Address Template", "address-template"),
        ("Terms and Conditions Template", "terms-and-conditions"),
    ],
}

# Smart replacement rules
REPLACEMENTS = [
    ("ERPNext", "IDO"),
    ("ERPNEXT", "IDO"),
    ("erpnext", "ido"),
    ("Erpnext", "IDO"),
]

# Patterns to SKIP during replacement (preserve these as-is)
SKIP_PATTERNS = [
    r"```[\s\S]*?```",                  # fenced code blocks
    r"`[^`\n]+`",                        # inline code
    r"https?://[^\s\)\]]*erpnext[^\s\)\]]*",  # URLs with erpnext
    r"erpnext\.com[^\s\)\]]*",          # erpnext.com references
    r"frappe\.erpnext[^\s]*",           # python module refs
    r"apps/erpnext[^\s]*",             # filesystem paths
    r"from\s+erpnext[^\n]*",          # python imports
    r"import\s+erpnext[^\n]*",        # python imports
    r"pip\s+install\s+erpnext[^\n]*", # pip install commands
    r"bench\s+get-app\s+erpnext[^\n]*", # bench commands
]

# DocType names containing ERPNext that should be preserved
SAFE_NAMES = [
    "ERPNext Settings",
    "ERPNext Integrations",
    "ERPNext Integration Settings",
]


# ================================================================
# PHASE 1: SCRAPING & CONVERSION
# ================================================================

def find_skip_ranges(text):
    """Find character ranges that should NOT be modified."""
    skip_ranges = []
    for pattern in SKIP_PATTERNS:
        for match in re.finditer(pattern, text):
            skip_ranges.append((match.start(), match.end()))
    for name in SAFE_NAMES:
        for match in re.finditer(re.escape(name), text):
            skip_ranges.append((match.start(), match.end()))
    return skip_ranges


def is_in_skip_range(pos, skip_ranges):
    for start, end in skip_ranges:
        if start <= pos < end:
            return True
    return False


def smart_replace(text):
    """Replace ERPNext → IDO while respecting skip patterns."""
    if not text:
        return text

    result = text
    for pattern, replacement in REPLACEMENTS:
        skip_ranges = find_skip_ranges(result)
        new_result = []
        last_end = 0
        for match in re.finditer(re.escape(pattern), result):
            start, end = match.start(), match.end()
            if is_in_skip_range(start, skip_ranges):
                continue
            new_result.append(result[last_end:start])
            new_result.append(replacement)
            last_end = end
        new_result.append(result[last_end:])
        result = "".join(new_result)
    return result


def fetch_article(slug):
    """Fetch a single article from docs.frappe.io."""
    import requests
    from bs4 import BeautifulSoup

    url = f"{BASE_URL}/{slug}"
    try:
        resp = requests.get(url, timeout=15, headers={
            "User-Agent": "IDO-Docs-Builder/1.0"
        })
        if resp.status_code != 200:
            print(f"    ⚠  HTTP {resp.status_code} for {slug}")
            return None

        soup = BeautifulSoup(resp.text, "html.parser")

        # Extract main content area
        # The docs.frappe.io site uses a specific content structure
        content_el = (
            soup.find("article") or
            soup.find("div", class_="from-markdown") or
            soup.find("div", class_="wiki-content") or
            soup.find("main")
        )

        if not content_el:
            # Fallback: try to get the main prose content
            content_el = soup.find("div", class_="prose")

        if not content_el:
            print(f"    ⚠  No content found for {slug}")
            return None

        # Clean up: remove nav, sidebar, header elements
        for tag in content_el.find_all(["nav", "header", "footer", "aside"]):
            tag.decompose()
        for tag in content_el.find_all(class_=["sidebar", "toc", "breadcrumb", "nav"]):
            tag.decompose()

        # Get text content (preserving some structure)
        content_html = str(content_el)

        # Also extract clean text for subtitle/description
        text_content = content_el.get_text(separator=" ", strip=True)
        # First 200 chars as subtitle
        subtitle = text_content[:200].rsplit(" ", 1)[0] + "..." if len(text_content) > 200 else text_content

        return {
            "content_html": content_html,
            "subtitle": subtitle,
            "url": url
        }

    except Exception as e:
        print(f"    ✗  Error fetching {slug}: {e}")
        return None


def scrape_all():
    """Scrape all ERPNext documentation and convert to IDO-branded JSON."""
    print("\n" + "█" * 70)
    print("█  IDO DOCS BUILDER — PHASE 1: SCRAPE & CONVERT")
    print(f"█  Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("█" * 70)

    # Count total articles
    total = sum(len(articles) for articles in DOC_STRUCTURE.values())
    print(f"\n  📊 Total articles to process: {total}")
    print(f"  📂 Categories: {len(DOC_STRUCTURE)}")

    results = {
        "metadata": {
            "generated_at": datetime.now().isoformat(),
            "source": "docs.frappe.io/erpnext",
            "total_categories": len(DOC_STRUCTURE),
            "total_articles": 0,
            "branding": "IDO (converted from ERPNext)"
        },
        "categories": [],
        "articles": []
    }

    article_count = 0
    failed_count = 0
    current = 0

    for category_name, articles in DOC_STRUCTURE.items():
        # Convert category name
        converted_category = smart_replace(category_name)
        print(f"\n  ╔══ {converted_category} ({len(articles)} articles)")

        results["categories"].append({
            "category_name": converted_category,
            "original_name": category_name,
            "description": f"Documentation for {converted_category} module"
        })

        for title, slug in articles:
            current += 1
            progress = f"[{current}/{total}]"

            # Convert title
            converted_title = smart_replace(title)
            print(f"  ║  {progress} {converted_title}...", end=" ", flush=True)

            # Fetch content
            article_data = fetch_article(slug)

            if article_data:
                # Apply smart replacement to content
                converted_content = smart_replace(article_data["content_html"])
                converted_subtitle = smart_replace(article_data["subtitle"])

                results["articles"].append({
                    "title": converted_title,
                    "original_title": title,
                    "category": converted_category,
                    "content": converted_content,
                    "subtitle": converted_subtitle,
                    "slug": slug,
                    "source_url": article_data["url"]
                })
                article_count += 1
                print("✓")
            else:
                failed_count += 1
                print("✗")

            # Be nice to the server
            time.sleep(0.5)

        print(f"  ╚══ Done")

    results["metadata"]["total_articles"] = article_count

    # Save JSON
    output_file = "ido_help_articles.json"
    with open(output_file, "w", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False, indent=2)

    print(f"\n  {'─' * 60}")
    print(f"  ✓ Scraped: {article_count} articles")
    print(f"  ✗ Failed:  {failed_count} articles")
    print(f"  💾 Saved:   {output_file} ({os.path.getsize(output_file) / 1024:.0f} KB)")
    print(f"\n  Next step: Import to Frappe")
    print(f"  $ bench --site mysite.local console")
    print(f"  >>> exec(open('ido_docs_builder.py').read())")
    print(f"  >>> import_to_frappe('ido_help_articles.json')")

    return output_file


# ================================================================
# PHASE 2: IMPORT TO FRAPPE
# ================================================================

def import_to_frappe(json_file, dry_run=True):
    """
    Import the JSON file into Frappe's Help Article DocType.
    Must be run from inside bench console.

    Args:
        json_file: Path to the ido_help_articles.json file
        dry_run: If True, only shows what would be created (default: True)
    """
    try:
        import frappe
    except ImportError:
        print("ERROR: This function must be run from bench console.")
        print("  $ bench --site mysite.local console")
        print("  >>> exec(open('ido_docs_builder.py').read())")
        print("  >>> import_to_frappe('ido_help_articles.json')")
        return

    print("\n" + "█" * 70)
    print("█  IDO DOCS BUILDER — PHASE 2: IMPORT TO FRAPPE")
    print(f"█  Mode: {'DRY RUN' if dry_run else 'LIVE IMPORT'}")
    print(f"█  Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("█" * 70)

    # Load JSON
    with open(json_file, "r", encoding="utf-8") as f:
        data = json.load(f)

    categories = data.get("categories", [])
    articles = data.get("articles", [])

    print(f"\n  📂 Categories to create: {len(categories)}")
    print(f"  📝 Articles to create:   {len(articles)}")

    if not dry_run:
        confirm = input("\n  ⚠  This will CREATE records in the database.")
        confirm = input("  Type 'YES' to proceed: ")
        if confirm != "YES":
            print("  Aborted.")
            return

    # Step 1: Create Help Categories
    print(f"\n  ── Creating Help Categories ──")
    category_map = {}

    for cat in categories:
        cat_name = cat["category_name"]

        if dry_run:
            print(f"    [DRY RUN] Would create category: {cat_name}")
            category_map[cat_name] = cat_name
        else:
            # Check if exists
            if frappe.db.exists("Help Category", cat_name):
                print(f"    ⏭  Category exists: {cat_name}")
                category_map[cat_name] = cat_name
            else:
                try:
                    doc = frappe.get_doc({
                        "doctype": "Help Category",
                        "category_name": cat_name,
                        "description": cat.get("description", ""),
                    })
                    doc.insert(ignore_permissions=True)
                    category_map[cat_name] = doc.name
                    print(f"    ✓  Created: {cat_name}")
                except Exception as e:
                    print(f"    ✗  Error creating {cat_name}: {e}")
                    category_map[cat_name] = None

    # Step 2: Create Help Articles
    print(f"\n  ── Creating Help Articles ──")
    created = 0
    skipped = 0
    errors = 0

    for i, article in enumerate(articles, 1):
        title = article["title"]
        category = article["category"]
        content = article.get("content", "")
        subtitle = article.get("subtitle", "")

        progress = f"[{i}/{len(articles)}]"

        if dry_run:
            print(f"    {progress} [DRY RUN] {title} → {category}")
            created += 1
        else:
            # Check if article with same title exists
            if frappe.db.exists("Help Article", {"title": title}):
                print(f"    {progress} ⏭  Exists: {title}")
                skipped += 1
                continue

            try:
                doc = frappe.get_doc({
                    "doctype": "Help Article",
                    "title": title,
                    "category": category_map.get(category, category),
                    "content": content,
                    "published": 1,
                })
                doc.insert(ignore_permissions=True)
                created += 1
                if i % 10 == 0:
                    print(f"    {progress} ✓  Created {created} so far...")
            except Exception as e:
                errors += 1
                print(f"    {progress} ✗  Error: {title} — {e}")

    # Commit if live
    if not dry_run:
        frappe.db.commit()

    # Summary
    print(f"\n  {'─' * 60}")
    print(f"  ✓ Created:  {created}")
    print(f"  ⏭ Skipped:  {skipped}")
    print(f"  ✗ Errors:   {errors}")

    if dry_run:
        print(f"\n  ℹ  This was a DRY RUN. No records were created.")
        print(f"     To import for real, run:")
        print(f"     >>> import_to_frappe('{json_file}', dry_run=False)")
    else:
        print(f"\n  ✓ All records committed to database.")
        print(f"  🔄 Don't forget: bench --site mysite.local clear-cache")


# ================================================================
# CLI ENTRY POINT
# ================================================================

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "scrape":
        scrape_all()
    elif len(sys.argv) > 1 and sys.argv[1] == "import":
        json_file = sys.argv[2] if len(sys.argv) > 2 else "ido_help_articles.json"
        # This won't work outside bench, but give helpful message
        print("Import must be run from bench console. See instructions above.")
    else:
        print("""
IDO Documentation Builder
========================

Usage:
  Step 1 — Scrape ERPNext docs and convert to IDO:
    $ python3 ido_docs_builder.py scrape

  Step 2 — Import to Frappe (from bench console):
    $ bench --site mysite.local console
    >>> exec(open('ido_docs_builder.py').read())
    >>> import_to_frappe('ido_help_articles.json')           # dry run
    >>> import_to_frappe('ido_help_articles.json', dry_run=False)  # live
        """)
