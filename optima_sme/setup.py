import frappe
from frappe.custom.doctype.custom_field.custom_field import create_custom_fields

CUSTOM_FIELDS = {
	"Payment Entry": [
		{
			"fieldname": "optima_sme_section",
			"label": "OPTIMA SME",
			"fieldtype": "Section Break",
			"insert_after": "contact_email",
			"collapsible": 1,
		},
		{
			"bold": 1,
            "fieldname": "osme_shift_posttime",
            "fieldtype": "Datetime",
            "label": "Shift Posttime",
            "insert_after": "optima_sme_section",
        },
        
	],
	# ─ Sales Invoice 
	"Sales Invoice": [
		{
			"fieldname": "osme_shift",
			"label": "Shift",
            "fieldtype": "Data",
            "insert_after": "project",
            "description": "Shift code",
        }
    ],
}

def after_install():
	setup_customizations()


def after_migrate():
	setup_customizations()


def setup_customizations():
	create_custom_fields(CUSTOM_FIELDS, update=True)

	frappe.clear_cache(doctype="Payment Entry")