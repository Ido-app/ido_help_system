import re

import frappe

_KB_CATEGORY_PATTERN = re.compile(r"^/kb/([^/]+)/?$")


def kb_category_intercept():
	# Frappe core registers /kb/<category> -> Help Article list view in its own
	# hooks.py; that rule loads before ours so website_route_rules can't override
	# it. before_request hook return values are discarded in frappe/app.py, so
	# we can't return a Response either. Instead, mutate the request so Frappe's
	# renderer chain (frappe.website.serve.get_response reads request.path) sees
	# /kb_category and picks up our www page. Article URLs /kb/<cat>/<slug>
	# have two path segments and are not matched.
	request = getattr(frappe.local, "request", None)
	if not request:
		return

	match = _KB_CATEGORY_PATTERN.match(request.path)
	if not match:
		return

	slug = match.group(1)
	if not frappe.db.exists("Help Category", {"route": "kb/" + slug, "published": 1}):
		return

	# werkzeug 3.x stores Request.path as an instance attribute set from environ
	# at construction time, so changing environ alone isn't enough — assign both
	# to keep them consistent for any code that reads either source.
	request.path = "/kb_category"
	request.environ["PATH_INFO"] = "/kb_category"

	frappe.local.form_dict["category"] = slug
