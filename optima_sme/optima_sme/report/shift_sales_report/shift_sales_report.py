import frappe
from frappe import _
from frappe.utils import now_datetime


def execute(filters=None):
	filters = frappe._dict(filters or {})
	if not filters.get("pos_opening_entry"):
		frappe.throw(_("Please select a POS Opening Entry."))

	shift = get_shift_period(filters.pos_opening_entry)
	conditions = [
		"si.docstatus = 1",
		"si.is_pos = 1",
		"si.pos_profile = %(pos_profile)s",
		"si.creation >= %(period_start)s",
		"si.creation <= %(period_end)s",
	]
	query_filters = {
		"pos_profile": shift.pos_profile,
		"period_start": shift.period_start_date,
		"period_end": shift.period_end_date,
		"pos_opening_entry": shift.name,
	}

	for filter_name, field_name in (
		("item_filter", "sii.item_code"),
		("customer_name_filter", "si.customer"),
		("customer_group_filter", "si.customer_group"),
		("owner_filter", "si.owner"),
	):
		value = filters.get(filter_name)
		if value:
			conditions.append(f"{field_name} = %({filter_name})s")
			query_filters[filter_name] = value

	columns = [
		{
			"fieldname": "pos_opening_entry",
			"label": _("Shift"),
			"fieldtype": "Link",
			"options": "POS Opening Entry",
			"width": 160,
		},
		{
			"fieldname": "name",
			"label": _("Invoice No"),
			"fieldtype": "Link",
			"options": "Sales Invoice",
			"width": 150,
		},
		{
			"fieldname": "item_code",
			"label": _("Item Code"),
			"fieldtype": "Link",
			"options": "Item",
			"width": 150,
		},
		{"fieldname": "item_name", "label": _("Item Name"), "fieldtype": "Data", "width": 200},
		{"fieldname": "qty", "label": _("Quantity"), "fieldtype": "Float", "width": 90},
		{
			"fieldname": "amount",
			"label": _("Amount"),
			"fieldtype": "Currency",
			"options": "currency",
			"width": 120,
		},
		{
			"fieldname": "currency",
			"label": _("Currency"),
			"fieldtype": "Link",
			"options": "Currency",
			"width": 100,
		},
		{
			"fieldname": "customer",
			"label": _("Customer"),
			"fieldtype": "Link",
			"options": "Customer",
			"width": 150,
		},
		{"fieldname": "customer_name", "label": _("Customer Name"), "fieldtype": "Data", "width": 180},
		{
			"fieldname": "customer_group",
			"label": _("Customer Group"),
			"fieldtype": "Link",
			"options": "Customer Group",
			"width": 150,
		},
		{
			"fieldname": "owner",
			"label": _("Owner"),
			"fieldtype": "Link",
			"options": "User",
			"width": 180,
		},
		{"fieldname": "creation", "label": _("Created On"), "fieldtype": "Datetime", "width": 160},
		{"fieldname": "posting_date", "label": _("Posting Date"), "fieldtype": "Date", "width": 110},
		{"fieldname": "posting_time", "label": _("Posting Time"), "fieldtype": "Time", "width": 100},
	]

	data = frappe.db.sql(
		f"""
		SELECT
			%(pos_opening_entry)s AS pos_opening_entry,
			si.name,
			sii.item_code,
			sii.item_name,
			sii.qty,
			sii.amount,
			si.currency,
			si.customer,
			si.customer_name,
			si.customer_group,
			si.owner,
			si.creation,
			si.posting_date,
			si.posting_time
		FROM `tabSales Invoice` si
		INNER JOIN `tabSales Invoice Item` sii
			ON sii.parent = si.name
		WHERE {" AND ".join(conditions)}
		ORDER BY si.creation DESC, si.name, sii.idx
		""",
		query_filters,
		as_dict=True,
	)

	return columns, data


def get_shift_period(pos_opening_entry):
	shift = frappe.db.get_value(
		"POS Opening Entry",
		pos_opening_entry,
		["name", "docstatus", "pos_profile", "period_start_date", "pos_closing_entry"],
		as_dict=True,
	)
	if not shift or shift.docstatus != 1:
		frappe.throw(_("Select a submitted POS Opening Entry."))

	shift.period_end_date = now_datetime()
	if shift.pos_closing_entry:
		closing_entry = frappe.db.get_value(
			"POS Closing Entry",
			shift.pos_closing_entry,
			["docstatus", "period_end_date"],
			as_dict=True,
		)
		if not closing_entry or closing_entry.docstatus != 1:
			frappe.throw(_("The selected shift has a closing entry that is not submitted."))
		shift.period_end_date = closing_entry.period_end_date

	return shift
