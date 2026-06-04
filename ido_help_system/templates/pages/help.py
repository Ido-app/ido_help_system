import json

import frappe
import requests


def get_context(context):
	context.no_cache = 1
	settings = frappe.get_doc("Support Settings", "Support Settings")
	s = settings

	# Get Started sections
	sections = json.loads(s.get_started_sections or "[]")
	context.get_started_sections = sections

	# Forum posts
	try:
		topics_data, post_params = get_forum_posts(s)
	except Exception:
		topics_data, post_params = [], {}
	context.post_params = post_params
	context.forum_url = s.forum_url
	context.topics = topics_data[:3]

	# Issues
	if frappe.session.user != "Guest":
		context.issues = frappe.get_list("Issue", fields=["name", "status", "subject", "modified"])[:3]
	else:
		context.issues = []

	# Load Help Categories and their Articles
	context.help_categories = frappe.get_all(
		"Help Category",
		filters={"published": 1},
		fields=["name", "category_name", "route"],
		order_by="category_name",
	)
	for cat in context.help_categories:
		cat["articles"] = frappe.get_all(
			"Help Article",
			filters={"category": cat["name"], "published": 1},
			fields=["name", "title", "route"],
			order_by="title",
		)


def get_forum_posts(s):
	if not s.forum_url or not s.get_latest_query:
		return [], {"title": s.post_title_key, "description": s.post_description_key}
	response = requests.get(s.forum_url + "/" + s.get_latest_query, timeout=10)
	response.raise_for_status()
	response_json = response.json()

	topics_data = {}  # it will actually be an array
	key_list = s.response_key_list.split(",")
	for key in key_list:
		topics_data = response_json.get(key) if not topics_data else topics_data.get(key)

	for topic in topics_data:
		topic["link"] = s.forum_url + "/" + s.post_route_string + "/" + str(topic.get(s.post_route_key))

	post_params = {"title": s.post_title_key, "description": s.post_description_key}
	return topics_data, post_params
