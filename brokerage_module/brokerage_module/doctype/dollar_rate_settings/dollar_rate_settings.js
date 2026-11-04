// Copyright (c) 2026, Rohan Sapkale and contributors
// For license information, please see license.txt

frappe.ui.form.on('Dollar Rate Settings', {
	refresh: function (frm) {
		frm.add_custom_button(__('Sync Live Rate Now'), function () {
			frappe.call({
				method: 'brokerage_module.brokerage_module.api.refresh_dollar_rate',
				freeze: true,
				freeze_message: __('Fetching live USD-to-INR rate...'),
				callback: function (r) {
					if (r.message && r.message.rate) {
						frm.reload_doc();
						frappe.show_alert({
							message: __('Live Rate Updated: 1 USD = ₹') + r.message.rate,
							indicator: 'green',
						});
					}
				},
			});
		}).addClass('btn-primary');
	},
});

