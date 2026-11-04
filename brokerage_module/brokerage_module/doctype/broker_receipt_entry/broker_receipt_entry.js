// Copyright (c) 2026, Rohan Sapkale and contributors
// For license information, please see license.txt

frappe.ui.form.on('Broker Receipt Entry', {
    refresh: function(frm) {
        if (frm.doc.docstatus === 1) {
            frm.add_custom_button(__('View Voucher'), function() {
                frappe.set_route('Form', frm.doc.voucher_type, frm.doc.voucher_no);
            });
        }
    },
    voucher_no: function(frm) {
        if (frm.doc.voucher_no && frm.doc.voucher_type) {
            frappe.call({
                method: 'brokerage_module.brokerage_module.api.get_voucher_payment_details',
                args: {
                    voucher_type: frm.doc.voucher_type,
                    voucher_no: frm.doc.voucher_no
                },
                callback: function(r) {
                    if (r.message && r.message.voucher) {
                        const v = r.message.voucher;
                        frm.set_value('broker', v.broker);
                        frm.set_value('broker_name', v.broker_name);
                        frm.set_value('voucher_total_amount', r.message.total_amount);
                        frm.set_value('previously_paid_amount', r.message.paid_amount);
                        frm.set_value('current_balance_amount', r.message.balance_amount);
                    }
                }
            });
        }
    },
    amount: function(frm) {
        const prior = flt(frm.doc.previously_paid_amount || 0);
        const cur = flt(frm.doc.amount || 0);
        const tot = flt(frm.doc.voucher_total_amount || 0);
        const paidAfter = prior + cur;
        frm.set_value('total_paid_after', paidAfter);
        frm.set_value('balance_amount', Math.max(0, tot - paidAfter));
    }
});
