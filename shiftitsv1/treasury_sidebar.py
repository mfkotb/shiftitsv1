"""Desk sidebar of the Treasury module (optional treasury app).

The treasury app ships no sidebar of its own, so this one is kept as a site sidebar
(`standard = 0`): nothing exports it into an app folder, and migrate's orphan cleanup,
which only removes standard sidebars without a file, leaves it alone. It is rewritten on
every migrate, so this file is the place to change it.
"""

import frappe

MODULE = "Treasury"
TITLE = "Treasury"


def link(label, link_to, link_type="DocType", icon=None, child=0):
	return {
		"type": "Link",
		"label": label,
		"link_type": link_type,
		"link_to": link_to,
		"icon": icon,
		"child": child,
		"collapsible": 1,
	}


def section(label, icon, keep_closed=0):
	return {
		"type": "Section Break",
		"label": label,
		"icon": icon,
		"indent": 1,
		"collapsible": 1,
		"keep_closed": keep_closed,
	}


REPORTS = (
	"Treasury Ledger",
	"Treasury Daily Summary",
	"Unposted Treasury Vouchers",
	"Treasury Cash Differences",
	"Treasury Transfers In Transit",
)


def get_items():
	return [
		link("Home", "Treasury Management", "Workspace", "house"),
		link("Treasury Voucher", "Treasury Voucher", icon="receipt-text"),
		link("Treasury Transfer", "Treasury Transfer", icon="arrow-left-right"),
		link("Treasury Closing", "Treasury Closing", icon="lock"),
		link("Treasury Desk", "treasury-desk", "Page", "monitor"),
		section("Master Data", "database"),
		link("Treasury", "Treasury", child=1),
		link("Treasury Item", "Treasury Item", child=1),
		link("Treasury Denomination", "Treasury Denomination", child=1),
		link("Treasury Settings", "Treasury Settings", child=1),
		section("Reports", "sheet", keep_closed=1),
		*(link(report, report, "Report", child=1) for report in REPORTS),
	]


def sync_treasury_sidebar():
	"""Create or reset the Treasury sidebar, when the treasury app is installed."""
	if "treasury" not in frappe.get_installed_apps() or not frappe.db.exists("Module Def", MODULE):
		return

	name = frappe.db.get_value("Sidebar", {"module": MODULE}, "name")
	if name and frappe.db.get_value("Sidebar", name, "standard"):
		# a sidebar the treasury app shipped earlier: make it a site sidebar before saving, so
		# developer mode does not export it into the treasury app
		frappe.db.set_value("Sidebar", name, "standard", 0, update_modified=False)

	doc = frappe.get_doc("Sidebar", name) if name else frappe.new_doc("Sidebar")
	doc.update({"module": MODULE, "title": TITLE, "header_icon": "wallet", "standard": 0})
	doc.set("items", get_items())
	doc.flags.ignore_permissions = True
	doc.save()
