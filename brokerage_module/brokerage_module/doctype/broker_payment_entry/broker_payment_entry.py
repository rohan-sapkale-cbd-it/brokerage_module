# Copyright (c) 2026, Rohan Sapkale and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document
from frappe.utils import flt, nowdate, getdate
from frappe import _


def sync_voucher_settlement(voucher_type, voucher_no):
    """
    Recalculates settled_amount, outstanding_amount, and settlement_status on the voucher
    from all active (submitted) Broker Payment Entry and Broker Receipt Entry documents.
    """
    if not voucher_type or not voucher_no or not frappe.db.exists(voucher_type, voucher_no):
        return

    v_doc = frappe.get_doc(voucher_type, voucher_no)
    total_amt = flt(v_doc.grand_total if flt(v_doc.grand_total) > 0 else v_doc.trade_amount)

    pmt_paid = 0.0
    if frappe.db.table_exists("Broker Payment Entry"):
        res_pmt = frappe.db.sql("""
            SELECT COALESCE(SUM(amount), 0)
            FROM `tabBroker Payment Entry`
            WHERE voucher_no = %s AND docstatus = 1
        """, (voucher_no,))
        pmt_paid = flt(res_pmt[0][0]) if res_pmt else 0.0

    rcp_paid = 0.0
    if frappe.db.table_exists("Broker Receipt Entry"):
        res_rcp = frappe.db.sql("""
            SELECT COALESCE(SUM(amount), 0)
            FROM `tabBroker Receipt Entry`
            WHERE voucher_no = %s AND docstatus = 1
        """, (voucher_no,))
        rcp_paid = flt(res_rcp[0][0]) if res_rcp else 0.0

    total_settled = round(pmt_paid + rcp_paid, 2)
    outstanding = max(0.0, round(total_amt - total_settled, 2))

    # Get latest payment / receipt date
    latest_pmt_date = None
    if frappe.db.table_exists("Broker Payment Entry") and frappe.db.table_exists("Broker Receipt Entry"):
        res_date = frappe.db.sql("""
            SELECT MAX(posting_date) FROM (
                SELECT posting_date FROM `tabBroker Payment Entry` WHERE voucher_no = %s AND docstatus = 1
                UNION ALL
                SELECT posting_date FROM `tabBroker Receipt Entry` WHERE voucher_no = %s AND docstatus = 1
            ) t
        """, (voucher_no, voucher_no))
        latest_pmt_date = res_date[0][0] if res_date and res_date[0][0] else None

    if total_settled >= total_amt and total_amt > 0:
        settlement_status = "Settled"
        settlement_date = latest_pmt_date or nowdate()
    elif total_settled > 0:
        settlement_status = "Partially Settled"
        settlement_date = latest_pmt_date or nowdate()
    else:
        settlement_status = "Pending"
        settlement_date = None

    update_dict = {
        "settled_amount": total_settled,
        "outstanding_amount": outstanding,
        "settlement_status": settlement_status,
        "settlement_date": settlement_date,
    }
    frappe.db.set_value(voucher_type, voucher_no, update_dict, update_modified=False)
    frappe.db.commit()


class BrokerPaymentEntry(Document):
    def validate(self):
        if not self.broker:
            frappe.throw(_("Please select a Broker."))
        if not self.voucher_no:
            frappe.throw(_("Please select a Voucher to apply this payment against."))
        if flt(self.amount) <= 0:
            frappe.throw(_("Payment Amount must be greater than zero."))

        v_type = self.voucher_type or "Broker Purchase Entry"
        if not frappe.db.exists(v_type, self.voucher_no):
            frappe.throw(_("Voucher {0} of type {1} not found.").format(self.voucher_no, v_type))

        v_doc = frappe.get_doc(v_type, self.voucher_no)
        if v_doc.docstatus != 1:
            frappe.throw(_("Cannot record payment against {0} voucher {1}. Voucher must be submitted.").format(
                "cancelled" if v_doc.docstatus == 2 else "draft", self.voucher_no
            ))

        tot = flt(v_doc.grand_total if flt(v_doc.grand_total) > 0 else v_doc.trade_amount)
        self.voucher_total_amount = round(tot, 2)

        if not self.broker_name:
            self.broker_name = v_doc.broker_name or frappe.db.get_value("Brokers", self.broker, "broker_name") or self.broker

        # Sum existing submitted payments & receipts against this voucher excluding self
        is_existing = bool(self.name and frappe.db.exists("Broker Payment Entry", self.name))
        cond_pmt = "AND name != %s" if is_existing else ""
        args_pmt = [self.voucher_no, self.name] if is_existing else [self.voucher_no]

        prior_pmt = 0.0
        if frappe.db.table_exists("Broker Payment Entry"):
            res = frappe.db.sql(f"""
                SELECT COALESCE(SUM(amount), 0)
                FROM `tabBroker Payment Entry`
                WHERE voucher_no = %s AND docstatus = 1 {cond_pmt}
            """, args_pmt)
            prior_pmt = flt(res[0][0]) if res else 0.0

        prior_rcp = 0.0
        if frappe.db.table_exists("Broker Receipt Entry"):
            res = frappe.db.sql("""
                SELECT COALESCE(SUM(amount), 0)
                FROM `tabBroker Receipt Entry`
                WHERE voucher_no = %s AND docstatus = 1
            """, (self.voucher_no,))
            prior_rcp = flt(res[0][0]) if res else 0.0

        prior_paid = round(prior_pmt + prior_rcp, 2)
        self.previously_paid_amount = prior_paid
        self.current_balance_amount = max(0.0, round(self.voucher_total_amount - prior_paid, 2))

        if self.current_balance_amount <= 0:
            frappe.throw(_("Voucher {0} is already fully settled.").format(self.voucher_no))

        if flt(self.amount) > round(self.current_balance_amount, 2) + 0.01:
            frappe.throw(
                _("Payment amount ({0}) cannot exceed remaining balance ({1}) on voucher {2}.").format(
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
