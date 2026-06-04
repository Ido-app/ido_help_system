import frappe
from frappe import _


def get_context(context):
	context.no_cache = 1

	slug = frappe.form_dict.category or ""
	route = "kb/" + slug

	category = frappe.db.get_value(
		"Help Category",
		{"route": route, "published": 1},
		["name", "category_name", "category_description", "route"],
		as_dict=True,
	)

	if not category:
		frappe.local.flags.redirect_location = "/help"
		raise frappe.Redirect

	context.category = category
	context.title = category.category_name
	context.show_sidebar = False

	context.articles = frappe.get_all(
		"Help Article",
		filters={"category": category.name, "published": 1},
		fields=["name", "title", "route"],
		order_by="title",
	)

	context.all_categories = frappe.get_all(
		"Help Category",
		filters={"published": 1},
		fields=["name", "category_name", "route"],
		order_by="category_name",
	)
	for cat in context.all_categories:
		cat["articles"] = frappe.get_all(
			"Help Article",
			filters={"category": cat["name"], "published": 1},
			fields=["name", "title", "route"],
			order_by="title",
		)
