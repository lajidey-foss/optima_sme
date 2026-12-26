frappe.query_reports["Shift Sales Report"] = {
	filters: [
		{
			fieldname: "pos_opening_entry",
			label: __("POS Opening Entry"),
			fieldtype: "Link",
			options: "POS Opening Entry",
			reqd: 1,
		},
		{
			fieldname: "item_filter",
			label: __("Item"),
			fieldtype: "Link",
			options: "Item",
		},
		{
			fieldname: "customer_name_filter",
			label: __("Customer"),
			fieldtype: "Link",
			options: "Customer",
		},
		{
			fieldname: "customer_group_filter",
			label: __("Customer Group"),
			fieldtype: "Link",
			options: "Customer Group",
		},
		{
			fieldname: "owner_filter",
			label: __("Creator"),
			fieldtype: "Link",
			options: "User",
		},
	],
};
