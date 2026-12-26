frappe.query_reports["Shift Payment Report"] = {
	filters: [
		{
			fieldname: "pos_opening_entry",
			label: __("POS Opening Entry"),
			fieldtype: "Link",
			options: "POS Opening Entry",
			reqd: 1,
		},
		{
			fieldname: "payment_entry",
			label: __("Payment Entry"),
			fieldtype: "Link",
			options: "Payment Entry",
		},
		{
			fieldname: "invoice",
			label: __("Sales Invoice"),
			fieldtype: "Link",
			options: "Sales Invoice",
		},
		{
			fieldname: "customer",
			label: __("Customer"),
			fieldtype: "Link",
			options: "Customer",
		},
		{
			fieldname: "mode_of_payment",
			label: __("Mode of Payment"),
			fieldtype: "Link",
			options: "Mode of Payment",
		},
		{
			fieldname: "owner",
			label: __("Creator"),
			fieldtype: "Link",
			options: "User",
		},
	],
};
