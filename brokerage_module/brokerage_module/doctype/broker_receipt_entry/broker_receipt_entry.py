# Copyright (c) 2026, Rohan Sapkale and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document
from frappe.utils import flt, nowdate, getdate
from frappe import _
from brokerage_module.brokerage_module.doctype.broker_payment_entry.broker_payment_entry import sync_voucher_settlement


class BrokerReceiptEntry(Document):
    def validate(self):
        if not self.broker:
            frappe.throw(_("Please select a Broker."))
        if not self.voucher_no:
            frappe.throw(_("Please select a Voucher to apply this receipt against."))
        if flt(self.amount) <= 0:
            frappe.throw(_("Receipt Amount must be greater than zero."))

        v_type = self.voucher_type or "Broker Sales Entry"
        if not frappe.db.exists(v_type, self.voucher_no):
            frappe.throw(_("Voucher {0} of type {1} not found.").format(self.voucher_no, v_type))

        v_doc = frappe.get_doc(v_type, self.voucher_no)
        if v_doc.docstatus != 1:
            frappe.throw(_("Cannot record receipt against {0} voucher {1}. Voucher must be submitted.").format(
                "cancelled" if v_doc.docstatus == 2 else "draft", self.voucher_no
            ))

        tot = flt(v_doc.grand_total if flt(v_doc.grand_total) > 0 else v_doc.trade_amount)
        self.voucher_total_amount = round(tot, 2)

        if not self.broker_name:
            self.broker_name = v_doc.broker_name or frappe.db.get_value("Brokers", self.broker, "broker_name") or self.broker

        # Sum existing submitted payments & receipts against this voucher excluding self
        prior_pmt = 0.0
        if frappe.db.table_exists("Broker Payment Entry"):
            res = frappe.db.sql("""
                SELECT COALESCE(SUM(amount), 0)
                FROM `tabBroker Payment Entry`
                WHERE voucher_no = %s AND docstatus = 1
            """, (self.voucher_no,))
            prior_pmt = flt(res[0][0]) if res else 0.0

        is_existing = bool(self.name and frappe.db.exists("Broker Receipt Entry", self.name))
        cond_rcp = "AND name != %s" if is_existing else ""
        args_rcp = [self.voucher_no, self.name] if is_existing else [self.voucher_no]

        prior_rcp = 0.0
        if frappe.db.table_exists("Broker Receipt Entry"):
            res = frappe.db.sql(f"""
                SELECT COALESCE(SUM(amount), 0)
                FROM `tabBroker Receipt Entry`
                WHERE voucher_no = %s AND docstatus = 1 {cond_rcp}
            """, args_rcp)
            prior_rcp = flt(res[0][0]) if res else 0.0

        prior_paid = round(prior_pmt + prior_rcp, 2)
        self.previously_paid_amount = prior_paid
        self.current_balance_amount = max(0.0, round(self.voucher_total_amount - prior_paid, 2))

        if self.current_balance_amount <= 0:
            frappe.throw(_("Voucher {0} is already fully settled.").format(self.voucher_no))

        if flt(self.amount) > round(self.current_balance_amount, 2) + 0.01:
            frappe.throw(
                _("Receipt amount ({0}) cannot exceed remaining balance ({1}) on voucher {2}.").format(
                    self.amount, self.current_balance_amount, self.voucher_no
                )
            )

        paid_after = round(prior_paid + flt(self.amount), 2)
        self.total_paid_after = paid_after
        self.balance_amount = max(0.0, round(self.voucher_total_amount - paid_after, 2))

    def on_submit(self):
        self.db_set("status", "Submitted")
        sync_voucher_settlement(self.voucher_type, self.voucher_no)

    def on_cancel(self):
        self.db_set("status", "Cancelled")
        sync_voucher_settlement(self.voucher_type, self.voucher_no)
