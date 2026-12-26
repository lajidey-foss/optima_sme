import frappe
from frappe import _
from frappe.utils import now_datetime


def execute(filters=None):
	filters = frappe._dict(filters or {})
	if not filters.get("pos_opening_entry"):
		frappe.throw(_("Please select a POS Opening Entry."))

	shift = get_shift_period(filters.pos_opening_entry)

	conditions = [
		"pe.docstatus = 1",
		"pe.payment_type = 'Receive'",
		"pe.party_type = 'Customer'",
		"pe.creation >= %(period_start)s",
		"pe.creation <= %(period_end)s",
		"per.parenttype = 'Payment Entry'",
		"per.reference_doctype = 'Sales Invoice'",
		"per.allocated_amount != 0",
		"si.docstatus = 1",
		"si.is_pos = 1",
		"si.company = pe.company",
		"si.customer = pe.party",
		"si.pos_profile = %(pos_profile)s",
	]
	query_filters = {
		"pos_profile": shift.pos_profile,
		"period_start": shift.period_start_date,
		"period_end": shift.period_end_date,
		"pos_opening_entry": shift.name,
	}

	for filter_name, field_name in (
		("payment_entry", "pe.name"),
		("invoice", "si.name"),
		("customer", "si.customer"),
		("mode_of_payment", "pe.mode_of_payment"),
		("owner", "pe.owner"),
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
			"fieldname": "payment_entry",
			"label": _("Payment Entry"),
			"fieldtype": "Link",
			"options": "Payment Entry",
			"width": 160,
		},
		{
			"fieldname": "invoice",
			"label": _("Sales Invoice"),
			"fieldtype": "Link",
			"options": "Sales Invoice",
			"width": 160,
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
			"fieldname": "allocated_amount",
			"label": _("Allocated Amount"),
			"fieldtype": "Currency",
			"options": "currency",
			"width": 140,
		},
		{
			"fieldname": "currency",
			"label": _("Currency"),
			"fieldtype": "Link",
			"options": "Currency",
			"width": 100,
		},
		{
			"fieldname": "mode_of_payment",
			"label": _("Mode of Payment"),
			"fieldtype": "Link",
			"options": "Mode of Payment",
			"width": 150,
		},
		{
			"fieldname": "owner",
			"label": _("Creator"),
			"fieldtype": "Link",
			"options": "User",
			"width": 180,
		},
		{"fieldname": "creation", "label": _("Created On"), "fieldtype": "Datetime", "width": 160},
		{"fieldname": "posting_date", "label": _("Posting Date"), "fieldtype": "Date", "width": 110},
		{"fieldname": "reference_no", "label": _("Reference No"), "fieldtype": "Data", "width": 150},
		{"fieldname": "reference_date", "label": _("Reference Date"), "fieldtype": "Date", "width": 110},
	]

	data = frappe.db.sql(
		f"""
		SELECT
			%(pos_opening_entry)s AS pos_opening_entry,
			pe.name AS payment_entry,
			si.name AS invoice,
			si.customer,
			si.customer_name,
			per.allocated_amount,
			pe.paid_from_account_currency AS currency,
			pe.mode_of_payment,
			pe.owner,
			pe.creation,
			pe.posting_date,
			pe.reference_no,
			pe.reference_date
		FROM `tabPayment Entry` pe
		INNER JOIN `tabPayment Entry Reference` per
			ON per.parent = pe.name
		INNER JOIN `tabSales Invoice` si
			ON si.name = per.reference_name
		WHERE {" AND ".join(conditions)}
		ORDER BY pe.creation DESC, pe.name, per.idx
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
