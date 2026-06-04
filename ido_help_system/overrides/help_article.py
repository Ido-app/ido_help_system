import frappe
from frappe.website.doctype.help_article.help_article import HelpArticle


class IDOHelpArticle(HelpArticle):
	def get_context(self, context):
		super().get_context(context)
		context.show_sidebar = False
		context.all_categories = frappe.get_all(
			"Help Category",
			filters={"published": 1},
			fields=["name", "category_name"],
			order_by="category_name",
		)
		for cat in context.all_categories:
			cat["articles"] = frappe.get_all(
				"Help Article",
				filters={"category": cat["name"], "published": 1},
				fields=["name", "title", "route"],
				order_by="title",
			)
