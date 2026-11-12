import frappe
from frappe.utils import nowdate, flt, add_days
from frappe import ValidationError
from brokerage_module.brokerage_module.api import (
    ensure_stock_group_setup,
    save_stock_group,
    get_stock_groups,
    save_item,
    get_items,
    get_all_brokers,
    get_broker_details,
    save_broker,
    get_broker_item_rate,
    save_rate_configuration,
    get_rate_configurations,
    save_purchase_entry,
    save_sales_entry,
    get_entries,
    get_item_wise_register,
    get_dashboard_summary,
    get_sales_outstanding_register,
    settle_sales_entry,
    get_dollar_rate,
    refresh_dollar_rate,
    get_payment_entry_bootstrap,
    get_vouchers_for_settlement,
    get_voucher_payment_details,
    save_payment_entry,
    save_receipt_entry,
    get_payment_register,
    get_receipt_register,
    get_full_voucher,
    get_quotation_masters,
    save_quotation_stock_item,
    delete_quotation_stock_item,
    save_quotation_container_type,
    save_quotation_port,
)


class TestRunner:
    def __init__(self):
        self.passed = 0
        self.failed = 0
        self.errors = []

    def assert_true(self, condition, message):
        if not condition:
            self.failed += 1
            err = f"[FAIL] {message}"
            self.errors.append(err)
            print(f"  {err}")
            raise AssertionError(message)
        else:
            self.passed += 1

    def assert_equal(self, actual, expected, message):
        if actual != expected:
            self.failed += 1
            err = f"[FAIL] {message} - Expected: {expected}, Got: {actual}"
            self.errors.append(err)
            print(f"  {err}")
            raise AssertionError(err)
        else:
            self.passed += 1

    def assert_almost_equal(self, actual, expected, tolerance=0.02, message=""):
        if abs(flt(actual) - flt(expected)) > tolerance:
            self.failed += 1
            err = f"[FAIL] {message} - Expected approx: {expected}, Got: {actual}"
            self.errors.append(err)
            print(f"  {err}")
            raise AssertionError(err)
        else:
            self.passed += 1

    def assert_raises(self, exception_type, callable_func, message=""):
        try:
            callable_func()
            self.failed += 1
            err = f"[FAIL] {message} - Expected exception {exception_type.__name__} but none was raised"
            self.errors.append(err)
            print(f"  {err}")
            raise AssertionError(err)
        except Exception as e:
            if isinstance(e, exception_type) or exception_type.__name__ in str(type(e)):
                self.passed += 1
            else:
                self.failed += 1
                err = f"[FAIL] {message} - Expected {exception_type.__name__}, but got {type(e).__name__}: {str(e)}"
                self.errors.append(err)
                print(f"  {err}")
                raise AssertionError(err)


def setup_prerequisites():
    """Ensure Company, Stock Groups, and Items exist."""
    # Ensure Company
    if not frappe.db.exists("DocType", "Company"):
        dt = frappe.new_doc("DocType")
        dt.name = "Company"
        dt.module = "Brokerage Module"
        dt.custom = 1
        dt.autoname = "field:company_name"
        dt.append("fields", {"fieldname": "company_name", "fieldtype": "Data", "label": "Company Name", "reqd": 1, "unique": 1})
        dt.append("fields", {"fieldname": "default_currency", "fieldtype": "Data", "label": "Default Currency"})
        dt.insert(ignore_permissions=True)
        frappe.db.commit()

    companies = frappe.get_all("Company", limit=1, pluck="name")
    if not companies:
        c = frappe.new_doc("Company")
        c.company_name = "Independent Test Trading Co"
        c.insert(ignore_permissions=True)
        frappe.db.commit()
        company = c.name
    else:
        company = companies[0]

    # Ensure Stock Groups
    ensure_stock_group_setup()
    save_stock_group({
        "stock_group_name": "Sugar & Sweeteners",
        "default_gst_rate": 5.0,
        "is_active": 1,
        "description": "Refined sugar, crystal sugar, organic sweeteners"
    })
    save_stock_group({
        "stock_group_name": "Grains & Pulses",
        "default_gst_rate": 5.0,
        "is_active": 1,
        "description": "Wheat, corn, lentils, pulses"
    })

    # Ensure Items
    item_1 = save_item({
        "item_code": "TEST-SUGAR-M30",
        "item_name": "Test Refined White Sugar M-30",
        "stock_group": "Sugar & Sweeteners",
        "stock_uom": "Quintal",
        "gst_rate": 5.0,
        "hsn_code": "1701",
        "standard_rate": 3800.0
    })["item_code"]

    item_2 = save_item({
        "item_code": "TEST-JAGGERY-BLOCK",
        "item_name": "Test Premium Kolhapur Jaggery",
        "stock_group": "Sugar & Sweeteners",
        "stock_uom": "Bag",
        "gst_rate": 5.0,
        "hsn_code": "1701",
        "standard_rate": 4200.0
    })["item_code"]

    item_3 = save_item({
        "item_code": "TEST-WHEAT-SHARBATI",
        "item_name": "Test MP Sharbati Wheat Grade A",
        "stock_group": "Grains & Pulses",
        "stock_uom": "Quintal",
        "gst_rate": 5.0,
        "hsn_code": "1001",
        "standard_rate": 2800.0
    })["item_code"]

    return company, item_1, item_2, item_3


def run_comprehensive_test_suite():
    t = TestRunner()
    print("=" * 70)
    print("STARTING INDEPENDENT COMPREHENSIVE TEST SUITE: BROKERAGE MODULE")
    print("=" * 70)

    company, item_sugar, item_jaggery, item_wheat = setup_prerequisites()
    print(f"[SETUP] Company: {company}")
    print(f"[SETUP] Items: {item_sugar}, {item_jaggery}, {item_wheat}")

    # --------------------------------------------------------------------------
    # SUITE 1: BROKER MASTER & CHECKPOINTS
    # --------------------------------------------------------------------------
    print("\n>>> SUITE 1: Broker Master, Checkpoints & Mutual Exclusivity Rules")

    # 1.1 Broker marked only for Purchase
    b_purch_only = save_broker({
        "broker_name": "Purchase Exclusive Commission Agent",
        "mobile_no": "9811002233",
        "city": "Mumbai",
        "state": "Maharashtra",
        "applicable_for_purchase": 1,
        "applicable_for_sales": 0,
        "purchase_brokerage_rules": [
            {
                "item": item_sugar,
                "brokerage_method": "Percentage",
                "percentage": 2.5,
                "per_bag": 0,
                "per_quintal": 0
            }
        ]
    })
    t.assert_equal(b_purch_only["applicable_for_purchase"], 1, "Broker should have applicable_for_purchase = 1")
    t.assert_equal(b_purch_only["applicable_for_sales"], 0, "Broker should have applicable_for_sales = 0")
    print(f"  [PASS] Broker {b_purch_only['name']} created with Purchase-only checkpoint.")

    # 1.2 Broker marked only for Sales
    b_sales_only = save_broker({
        "broker_name": "Sales Exclusive Commission Agent",
        "mobile_no": "9822003344",
        "city": "Nagpur",
        "state": "Maharashtra",
        "applicable_for_purchase": 0,
        "applicable_for_sales": 1,
        "sales_brokerage_rules": [
            {
                "item": item_wheat,
                "brokerage_method": "Per Quintal",
                "percentage": 0,
                "per_bag": 0,
                "per_quintal": 15.0
            }
        ]
    })
    t.assert_equal(b_sales_only["applicable_for_purchase"], 0, "Broker should have applicable_for_purchase = 0")
    t.assert_equal(b_sales_only["applicable_for_sales"], 1, "Broker should have applicable_for_sales = 1")
    print(f"  [PASS] Broker {b_sales_only['name']} created with Sales-only checkpoint.")

    # 1.3 Full-Spectrum Broker with 3-Method rules & Stock Group fallback
    b_universal = save_broker({
        "broker_name": "Universal Agro Commodities Broker",
        "mobile_no": "9833004455",
        "city": "Jalgaon",
        "state": "Maharashtra",
        "applicable_for_purchase": 1,
        "applicable_for_sales": 1,
        "purchase_brokerage_rules": [
            {
                "item": item_sugar,
                "brokerage_method": "Percentage",
                "percentage": 1.5,
                "per_bag": 0,
                "per_quintal": 0,
                "remarks": "1.5% on Sugar purchase"
            },
            {
                "stock_group": "Grains & Pulses",
                "brokerage_method": "Per Bag",
                "percentage": 0,
                "per_bag": 10.0,
                "per_quintal": 0,
                "remarks": "₹10/bag on Grains purchase fallback"
            }
        ],
        "sales_brokerage_rules": [
            {
                "item": item_sugar,
                "brokerage_method": "Per Quintal",
                "percentage": 0,
                "per_bag": 0,
                "per_quintal": 20.0,
                "remarks": "₹20/qtl on Sugar sell"
            },
            {
                "item": item_jaggery,
                "brokerage_method": "Per Bag",
                "percentage": 0,
                "per_bag": 15.0,
                "per_quintal": 0,
                "remarks": "₹15/bag on Jaggery sell"
            }
        ]
    })
    u_broker_id = b_universal["name"]
    t.assert_equal(u_broker_id.startswith("BRK-"), True, "Broker ID should start with BRK-")
    print(f"  [PASS] Universal Broker {u_broker_id} created with 3-method multi-rule matrices.")

    # 1.4 Test get_all_brokers performance API
    all_brokers = get_all_brokers(limit=200)
    t.assert_true(len(all_brokers) >= 3, "get_all_brokers must return at least 3 brokers")
    found_u = next((b for b in all_brokers if b["name"] == u_broker_id), None)
    t.assert_true(found_u is not None, "Universal broker must be in get_all_brokers")
    t.assert_equal(found_u["broker_name"], "Universal Agro Commodities Broker", "Broker name must match")
    t.assert_true(found_u.get("purchase_rules_count", 0) >= 2, "Should aggregate purchase rules count")
    print(f"  [PASS] get_all_brokers API verified with SQL aggregated rule counts.")

    # --------------------------------------------------------------------------
    # SUITE 2: BROKERAGE LOOKUP, INHERITANCE & DATE-WISE OVERRIDE
    # --------------------------------------------------------------------------
    print("\n>>> SUITE 2: Brokerage Rate Lookup & Date-Wise Override Engine")

    # 2.1 Direct Item Lookup in Purchase (Expect 1.5% Percentage)
    lk_p_sugar = get_broker_item_rate(broker=u_broker_id, item=item_sugar, entry_type="Purchase")
    t.assert_equal(lk_p_sugar["found"], True, "Lookup for Sugar purchase must succeed")
    t.assert_equal(lk_p_sugar["brokerage_method"], "Percentage", "Expected Percentage method")
    t.assert_almost_equal(lk_p_sugar["rate"], 1.5, message="Expected 1.5% rate")
    print(f"  [PASS] Direct item lookup: {lk_p_sugar['brokerage_method']} @ {lk_p_sugar['rate']}%")

    # 2.2 Stock Group Fallback Lookup (Wheat belongs to 'Grains & Pulses' -> Expect Per Bag ₹10)
    lk_p_wheat = get_broker_item_rate(broker=u_broker_id, item=item_wheat, entry_type="Purchase")
    t.assert_equal(lk_p_wheat["found"], True, "Lookup for Wheat purchase via Stock Group must succeed")
    t.assert_equal(lk_p_wheat["brokerage_method"], "Per Bag", "Expected Per Bag method from Stock Group")
    t.assert_almost_equal(lk_p_wheat["rate"], 10.0, message="Expected ₹10/bag")
    print(f"  [PASS] Stock Group inheritance lookup: {lk_p_wheat['brokerage_method']} @ ₹{lk_p_wheat['rate']}/bag")

    # 2.3 Date-Wise Rate Override (Override Sugar Purchase to Per Quintal ₹30 starting Today)
    rate_cfg = save_rate_configuration({
        "effective_date": nowdate(),
        "broker": u_broker_id,
        "status": "Active",
        "remarks": "Diwali Special Rate Override",
        "purchase_brokerage_rules": [
            {
                "item": item_sugar,
                "brokerage_method": "Per Quintal",
                "percentage": 0,
                "per_bag": 0,
                "per_quintal": 30.0,
                "remarks": "Overridden to ₹30/qtl"
            }
        ]
    })
    cfg_name = rate_cfg["name"]
    t.assert_true(cfg_name.startswith("BRC-"), "Rate config ID must start with BRC-")

    # Verify override applies on today
    lk_override = get_broker_item_rate(broker=u_broker_id, item=item_sugar, entry_type="Purchase", posting_date=nowdate())
    t.assert_equal(lk_override["brokerage_method"], "Per Quintal", "Date-wise override must take priority")
    t.assert_almost_equal(lk_override["rate"], 30.0, message="Expected overridden rate ₹30/qtl")
    t.assert_true("BRC-" in str(lk_override.get("source")) or "Rate Card" in str(lk_override.get("source")), "Source badge must indicate Rate Card / BRC-")
    print(f"  [PASS] Date-Wise Override active: {lk_override['brokerage_method']} @ ₹{lk_override['rate']}/qtl (Source: {lk_override['source']})")

    # Verify past date before effective_date does NOT get overridden
    lk_past = get_broker_item_rate(broker=u_broker_id, item=item_sugar, entry_type="Purchase", posting_date=add_days(nowdate(), -10))
    t.assert_equal(lk_past["brokerage_method"], "Percentage", "Past date must fallback to base broker master")
    t.assert_almost_equal(lk_past["rate"], 1.5, message="Expected base rate 1.5%")
    print(f"  [PASS] Past date fallback preserved: {lk_past['brokerage_method']} @ {lk_past['rate']}%")

    # --------------------------------------------------------------------------
    # SUITE 3: VOUCHER CREATION, VALIDATION & CALCULATIONS
    # --------------------------------------------------------------------------
    print("\n>>> SUITE 3: Voucher Creation, Validation & Financial Calculations")

    # 3.1 Eligibility Check: Try to book a Sales Voucher with Purchase-Only Broker -> MUST throw
    def try_invalid_sales():
        save_sales_entry({
            "posting_date": nowdate(),
            "company": company,
            "broker": b_purch_only["name"],
            "item": item_sugar,
            "quantity": 10,
            "bags": 20,
            "rate": 3800,
            "submit": True
        })
    t.assert_raises(ValidationError, try_invalid_sales, "Sales voucher on purchase-only broker must throw ValidationError")
    print("  [PASS] Broker checkpoint enforcement verified: Rejected sales entry for purchase-only broker.")

    # 3.2 Eligibility Check: Try to book a Purchase Voucher with Sales-Only Broker -> MUST throw
    def try_invalid_purchase():
        save_purchase_entry({
            "posting_date": nowdate(),
            "company": company,
            "broker": b_sales_only["name"],
            "item": item_wheat,
            "quantity": 10,
            "bags": 20,
            "rate": 2800,
            "submit": True
        })
    t.assert_raises(ValidationError, try_invalid_purchase, "Purchase voucher on sales-only broker must throw ValidationError")
    print("  [PASS] Broker checkpoint enforcement verified: Rejected purchase entry for sales-only broker.")

    # 3.3 Create Valid Multi-Item Purchase Voucher (Item 1: Sugar 100 Qtl @ 3800 + Item 2: Wheat 50 Qtl @ 2800)
    # Item 1: 100 * 3800 = 380,000 Trade. GST 5% = 19,000. Grand = 399,000. Brokerage = 100 * 30 = 3,000 (Date-wise override)
    # Item 2: 50 * 2800 = 140,000 Trade. GST 5% = 7,000. Grand = 147,000. Brokerage = 100 bags * 10 = 1,000 (Stock group)
    # Total Trade = 520,000. GST = 26,000. Grand Total = 546,000. Brokerage = 4,000.
    p_voucher = save_purchase_entry({
        "posting_date": nowdate(),
        "company": company,
        "broker": u_broker_id,
        "items": [
            {
                "item": item_sugar,
                "stock_group": "Sugar & Sweeteners",
                "quantity": 100,
                "bags": 200,
                "rate": 3800.0,
                "gst_rate": 5.0,
                "brokerage_method": "Per Quintal",
                "brokerage_rate": 30.0,
            },
            {
                "item": item_wheat,
                "stock_group": "Grains & Pulses",
                "quantity": 50,
                "bags": 100,
                "rate": 2800.0,
                "gst_rate": 5.0,
                "brokerage_method": "Per Bag",
                "brokerage_rate": 10.0,
            }
        ],
        "remarks": "Ref: CBD-IND-TEST-001 | Multi-item test trade",
        "submit": True
    })
    p_v_no = p_voucher["name"]
    t.assert_almost_equal(p_voucher["trade_amount"], 520000.0, message="Trade amount must be 520,000")
    t.assert_almost_equal(p_voucher["total_gst_amount"], 26000.0, message="GST amount must be 26,000")
    t.assert_almost_equal(p_voucher["grand_total"], 546000.0, message="Grand total must be 546,000")
    t.assert_almost_equal(p_voucher["brokerage_amount"], 4000.0, message="Brokerage amount must be 4,000")
    t.assert_equal(p_voucher["status"], "Submitted", "Voucher status must be Submitted")
    print(f"  [PASS] Purchase Voucher {p_v_no} submitted: Grand Total ₹{p_voucher['grand_total']} | Brokerage ₹{p_voucher['brokerage_amount']}")

    # 3.4 Create Valid Sales Voucher (Jaggery 50 Bags @ 4200)
    # 50 * 4200 = 210,000 Trade. GST 5% = 10,500. Grand = 220,500. Brokerage = 50 bags * 15 = 750.
    s_voucher = save_sales_entry({
        "posting_date": nowdate(),
        "company": company,
        "broker": u_broker_id,
        "item": item_jaggery,
        "quantity": 50,
        "bags": 50,
        "rate": 4200.0,
        "gst_rate": 5.0,
        "brokerage_method": "Per Bag",
        "brokerage_rate": 15.0,
        "submit": True
    })
    s_v_no = s_voucher["name"]
    t.assert_almost_equal(s_voucher["trade_amount"], 210000.0, message="Sales Trade amount must be 210,000")
    t.assert_almost_equal(s_voucher["grand_total"], 220500.0, message="Sales Grand total must be 220,500")
    t.assert_almost_equal(s_voucher["brokerage_amount"], 750.0, message="Sales Brokerage must be 750")
    print(f"  [PASS] Sales Voucher {s_v_no} submitted: Grand Total ₹{s_voucher['grand_total']} | Brokerage ₹{s_voucher['brokerage_amount']}")

    # --------------------------------------------------------------------------
    # SUITE 4: FOREX & DOLLAR RATE CONVERTER
    # --------------------------------------------------------------------------
    print("\n>>> SUITE 4: Forex Engine & Live Currency Converter")

    d_info = get_dollar_rate()
    t.assert_true("rate" in d_info and flt(d_info["rate"]) > 0, "Dollar rate must be positive float")
    t.assert_true("inr_to_usd" in d_info and flt(d_info["inr_to_usd"]) > 0, "Inverted INR rate must be positive")
    usd_rate = flt(d_info["rate"])
    expected_inr_conv = round(1.0 / usd_rate, 6)
    t.assert_almost_equal(d_info["inr_to_usd"], expected_inr_conv, tolerance=0.0001, message="Inverted rate must match 1/USD")
    print(f"  [PASS] Live Forex: 1 USD = ₹{usd_rate} | 1 INR = ${d_info['inr_to_usd']} (Source: {d_info['source']})")

    # --------------------------------------------------------------------------
    # SUITE 5: MULTI-ENTRY PAYMENT SUBSYSTEM (PURCHASE VOUCHER SETTLEMENT)
    # --------------------------------------------------------------------------
    print("\n>>> SUITE 5: Multi-Entry Payment Subsystem & Settlement Hooks")

    # 5.1 Test get_vouchers_for_settlement
    settleable = get_vouchers_for_settlement(broker=u_broker_id, voucher_type="Broker Purchase Entry", pending_only=True)
    target_v = next((v for v in settleable if v["voucher_no"] == p_v_no), None)
    t.assert_true(target_v is not None, f"Voucher {p_v_no} must be listed for settlement")
    t.assert_almost_equal(target_v["balance_amount"], 546000.0, message="Initial balance must equal grand total")
    print(f"  [PASS] get_vouchers_for_settlement returned voucher {p_v_no} with balance ₹{target_v['balance_amount']}.")

    # 5.2 Invalid Payment: Amount <= 0 -> MUST throw
    def try_zero_payment():
        save_payment_entry({
            "posting_date": nowdate(),
            "broker": u_broker_id,
            "voucher_type": "Broker Purchase Entry",
            "voucher_no": p_v_no,
            "amount": 0,
            "payment_mode": "Bank Transfer"
        })
    t.assert_raises(ValidationError, try_zero_payment, "Zero amount payment must throw ValidationError")
    print("  [PASS] Zero amount validation enforced.")

    # 5.3 Invalid Payment: Overpayment (paying ₹600,000 when balance is ₹546,000) -> MUST throw
    def try_overpayment():
        save_payment_entry({
            "posting_date": nowdate(),
            "broker": u_broker_id,
            "voucher_type": "Broker Purchase Entry",
            "voucher_no": p_v_no,
            "amount": 600000.0,
            "payment_mode": "Bank Transfer"
        })
    t.assert_raises(ValidationError, try_overpayment, "Overpayment exceeding balance must throw ValidationError")
    print("  [PASS] Overpayment boundary check enforced: Disallowed payment exceeding remaining balance.")

    # 5.4 Installment 1: Pay ₹200,000 via Bank Transfer
    pmt_1 = save_payment_entry({
        "posting_date": nowdate(),
        "broker": u_broker_id,
        "voucher_type": "Broker Purchase Entry",
        "voucher_no": p_v_no,
        "amount": 200000.0,
        "payment_mode": "Bank Transfer",
        "reference_no": "HDFC-NEFT-991",
        "remarks": "Installment 1 payment"
    })
    pmt_1_id = pmt_1["name"]
    t.assert_almost_equal(pmt_1["amount"], 200000.0, message="Amount paid should be 200,000")
    t.assert_almost_equal(pmt_1["total_paid_after"], 200000.0, message="total_paid_after should be 200,000")
    t.assert_almost_equal(pmt_1["balance_amount"], 346000.0, message="balance_amount should be 346,000")

    # Verify parent voucher was automatically updated by sync_voucher_settlement
    v_after_1 = frappe.get_doc("Broker Purchase Entry", p_v_no)
    t.assert_almost_equal(v_after_1.settled_amount, 200000.0, message="Voucher settled_amount must be 200,000")
    t.assert_almost_equal(v_after_1.outstanding_amount, 346000.0, message="Voucher outstanding_amount must be 346,000")
    t.assert_equal(v_after_1.settlement_status, "Partially Settled", "Voucher status must be Partially Settled")
    print(f"  [PASS] Installment 1 ({pmt_1_id}): ₹200,000 paid | Voucher {p_v_no} status: Partially Settled (Remaining: ₹{v_after_1.outstanding_amount})")

    # 5.5 Installment 2: Pay ₹146,000 via Cheque
    pmt_2 = save_payment_entry({
        "posting_date": nowdate(),
        "broker": u_broker_id,
        "voucher_type": "Broker Purchase Entry",
        "voucher_no": p_v_no,
        "amount": 146000.0,
        "payment_mode": "Cheque",
        "reference_no": "CHQ-00213",
        "remarks": "Installment 2 payment"
    })
    pmt_2_id = pmt_2["name"]
    t.assert_almost_equal(pmt_2["previously_paid_amount"], 200000.0, message="previously_paid_amount must be 200,000")
    t.assert_almost_equal(pmt_2["total_paid_after"], 346000.0, message="total_paid_after must be 346,000")
    t.assert_almost_equal(pmt_2["balance_amount"], 200000.0, message="balance_amount must be 200,000")

    v_after_2 = frappe.get_doc("Broker Purchase Entry", p_v_no)
    t.assert_almost_equal(v_after_2.settled_amount, 346000.0, message="Voucher settled_amount must be 346,000")
    t.assert_almost_equal(v_after_2.outstanding_amount, 200000.0, message="Voucher outstanding_amount must be 200,000")
    print(f"  [PASS] Installment 2 ({pmt_2_id}): ₹146,000 paid | Cumulative: ₹{v_after_2.settled_amount} | Balance: ₹{v_after_2.outstanding_amount}")

    # 5.6 Installment 3: Final settlement of ₹200,000 via RTGS
    pmt_3 = save_payment_entry({
        "posting_date": nowdate(),
        "broker": u_broker_id,
        "voucher_type": "Broker Purchase Entry",
        "voucher_no": p_v_no,
        "amount": 200000.0,
        "payment_mode": "RTGS/NEFT",
        "reference_no": "RTGS-88402",
        "remarks": "Final full settlement"
    })
    t.assert_almost_equal(pmt_3["balance_amount"], 0.0, message="balance_amount must be 0")

    v_after_3 = frappe.get_doc("Broker Purchase Entry", p_v_no)
    t.assert_almost_equal(v_after_3.settled_amount, 546000.0, message="Voucher settled_amount must be 546,000")
    t.assert_almost_equal(v_after_3.outstanding_amount, 0.0, message="Voucher outstanding_amount must be 0.0")
    t.assert_equal(v_after_3.settlement_status, "Settled", "Voucher status must be Settled")
    print(f"  [PASS] Installment 3 (Final): Voucher {p_v_no} fully Settled! (Outstanding: ₹0.0)")

    # 5.7 Attempt to record another payment on fully settled voucher -> MUST throw
    def try_post_settlement_pay():
        save_payment_entry({
            "posting_date": nowdate(),
            "broker": u_broker_id,
            "voucher_type": "Broker Purchase Entry",
            "voucher_no": p_v_no,
            "amount": 5000.0,
            "payment_mode": "Cash"
        })
    t.assert_raises(ValidationError, try_post_settlement_pay, "Payment on already settled voucher must throw ValidationError")
    print("  [PASS] Enforced lock on fully settled vouchers.")

    # 5.8 Verify get_voucher_payment_details timeline ledger
    details = get_voucher_payment_details(voucher_no=p_v_no)
    t.assert_equal(details["voucher"]["name"], p_v_no, "Voucher details must match voucher_no")
    t.assert_almost_equal(details["financials"]["total_amount"], 546000.0, message="Financials total amount must match")
    t.assert_almost_equal(details["financials"]["paid_amount"], 546000.0, message="Financials paid amount must match")
    t.assert_almost_equal(details["financials"]["balance_amount"], 0.0, message="Financials balance amount must be 0")
    t.assert_almost_equal(details["financials"]["progress_percent"], 100.0, message="Progress must be 100%")
    t.assert_equal(len(details["entries"]), 3, "Ledger must show exactly 3 installments")
    # Verify running ledger amounts in timeline
    t.assert_almost_equal(details["entries"][0]["running_paid"], 200000.0, message="Row 1 running paid = 200,000")
    t.assert_almost_equal(details["entries"][0]["running_balance"], 346000.0, message="Row 1 running bal = 346,000")
    t.assert_almost_equal(details["entries"][1]["running_paid"], 346000.0, message="Row 2 running paid = 346,000")
    t.assert_almost_equal(details["entries"][1]["running_balance"], 200000.0, message="Row 2 running bal = 200,000")
    t.assert_almost_equal(details["entries"][2]["running_paid"], 546000.0, message="Row 3 running paid = 546,000")
    t.assert_almost_equal(details["entries"][2]["running_balance"], 0.0, message="Row 3 running bal = 0.0")
    print("  [PASS] get_voucher_payment_details returned complete 3-entry ledger timeline with running balances.")

    # 5.9 Payment Cancellation & Status Reversal
    # Cancel Installment 3 (₹200,000)
    p3_doc = frappe.get_doc("Broker Payment Entry", pmt_3["name"])
    p3_doc.cancel()
    v_after_cancel = frappe.get_doc("Broker Purchase Entry", p_v_no)
    t.assert_almost_equal(v_after_cancel.settled_amount, 346000.0, message="settled_amount must revert to 346,000")
    t.assert_almost_equal(v_after_cancel.outstanding_amount, 200000.0, message="outstanding_amount must revert to 200,000")
    t.assert_equal(v_after_cancel.settlement_status, "Partially Settled", "settlement_status must revert to Partially Settled")
    print(f"  [PASS] Payment cancellation reversed settlement: Voucher reverted to Partially Settled (Due: ₹{v_after_cancel.outstanding_amount}).")

    # --------------------------------------------------------------------------
    # SUITE 6: MULTI-ENTRY RECEIPT SUBSYSTEM (SALES VOUCHER SETTLEMENT)
    # --------------------------------------------------------------------------
    print("\n>>> SUITE 6: Multi-Entry Receipt Subsystem (Sales Collections)")

    # Record partial receipt of ₹120,500 on Sales Voucher s_v_no (Grand total: ₹220,500)
    rcp_1 = save_receipt_entry({
        "posting_date": nowdate(),
        "broker": u_broker_id,
        "voucher_type": "Broker Sales Entry",
        "voucher_no": s_v_no,
        "amount": 120500.0,
        "payment_mode": "Bank Transfer",
        "reference_no": "ICICI-INW-772"
    })
    t.assert_almost_equal(rcp_1["balance_amount"], 100000.0, message="Balance should be 100,000")

    s_after_rcp1 = frappe.get_doc("Broker Sales Entry", s_v_no)
    t.assert_almost_equal(s_after_rcp1.settled_amount, 120500.0, message="Sales settled_amount must be 120,500")
    t.assert_almost_equal(s_after_rcp1.outstanding_amount, 100000.0, message="Sales outstanding_amount must be 100,000")
    t.assert_equal(s_after_rcp1.settlement_status, "Partially Settled", "Status must be Partially Settled")
    print(f"  [PASS] Receipt 1 recorded: ₹120,500 | Sales voucher {s_v_no} Partially Settled (Due: ₹{s_after_rcp1.outstanding_amount}).")

    # Record final receipt of ₹100,000
    rcp_2 = save_receipt_entry({
        "posting_date": nowdate(),
        "broker": u_broker_id,
        "voucher_type": "Broker Sales Entry",
        "voucher_no": s_v_no,
        "amount": 100000.0,
        "payment_mode": "UPI",
        "reference_no": "UPI-GPay-1102"
    })
    s_after_rcp2 = frappe.get_doc("Broker Sales Entry", s_v_no)
    t.assert_almost_equal(s_after_rcp2.settled_amount, 220500.0, message="Sales settled_amount must be 220,500")
    t.assert_almost_equal(s_after_rcp2.outstanding_amount, 0.0, message="Sales outstanding_amount must be 0")
    t.assert_equal(s_after_rcp2.settlement_status, "Settled", "Status must be Settled")
    print(f"  [PASS] Receipt 2 recorded: ₹100,000 | Sales voucher {s_v_no} fully Settled!")

    # --------------------------------------------------------------------------
    # SUITE 7: VOUCHER DELETION & CANCELLATION LOCKS
    # --------------------------------------------------------------------------
    print("\n>>> SUITE 7: Anti-Corruption Cancellation Locks")

    # Attempt to cancel Purchase Voucher p_v_no while active payments exist -> MUST throw
    def try_cancel_voucher_with_payments():
        v = frappe.get_doc("Broker Purchase Entry", p_v_no)
        v.cancel()
    t.assert_raises(ValidationError, try_cancel_voucher_with_payments, "Cancelling voucher with active payments must throw ValidationError")
    print("  [PASS] Anti-corruption lock verified: Prevented cancellation of voucher with active payment entries.")

    # --------------------------------------------------------------------------
    # SUITE 8: REGISTERS & AUDIT REPORTS
    # --------------------------------------------------------------------------
    print("\n>>> SUITE 8: Dedicated Payment/Receipt Registers & Audit Reports")

    # 8.1 Payment Register API
    pmt_reg = get_payment_register(broker=u_broker_id)
    t.assert_true(len(pmt_reg["records"]) >= 2, "Payment register must return submitted payment records")
    t.assert_true(pmt_reg["summary"]["total_payments_amount"] >= 346000.0, "Total payment amount must reflect submitted records")
    t.assert_true("Bank Transfer" in pmt_reg["summary"]["mode_breakdown"], "Mode breakdown must include Bank Transfer")
    print(f"  [PASS] Payment Register: {pmt_reg['summary']['submitted_entries']} entries | Total ₹{pmt_reg['summary']['total_payments_amount']} | Modes: {list(pmt_reg['summary']['mode_breakdown'].keys())}")

    # 8.2 Receipt Register API
    rcp_reg = get_receipt_register(broker=u_broker_id)
    t.assert_true(len(rcp_reg["records"]) >= 2, "Receipt register must return submitted receipt records")
    t.assert_true(rcp_reg["summary"]["total_receipts_amount"] >= 220500.0, "Total receipt amount must reflect submitted records")
    print(f"  [PASS] Receipt Register: {rcp_reg['summary']['submitted_entries']} entries | Total ₹{rcp_reg['summary']['total_receipts_amount']}")

    # 8.3 Purchase Register API (get_entries)
    purch_entries = get_entries(entry_type="Purchase", broker=u_broker_id)
    t.assert_true(purch_entries["total_count"] >= 1, "Must return purchase entries")
    t.assert_true(purch_entries["total_grand"] >= 546000.0, "Total grand must match")
    print(f"  [PASS] Purchase Register: {purch_entries['total_count']} vouchers | Grand Total ₹{purch_entries['total_grand']} | Brokerage ₹{purch_entries['total_brokerage']}")

    # 8.4 Sales Outstanding Register API
    out_reg = get_sales_outstanding_register(broker=u_broker_id)
    t.assert_true("summary" in out_reg, "Must return summary object")
    t.assert_true("brackets" in out_reg, "Must return aging brackets (0-7, 8-15, etc.)")
    print("  [PASS] Sales Outstanding Register verified with overdue aging buckets.")

    # 8.5 Dashboard Analytics
    dash = get_dashboard_summary()
    t.assert_true(dash["brokers"]["total"] >= 3, "Dashboard brokers total must be >= 3")
    t.assert_true(dash["purchase"]["count"] >= 1, "Dashboard purchase count must be >= 1")
    t.assert_true(dash["sales"]["count"] >= 1, "Dashboard sales count must be >= 1")
    print(f"  [PASS] Gateway Dashboard: {dash['brokers']['total']} brokers | Purchase: ₹{dash['purchase']['total_trade']} | Sales: ₹{dash['sales']['total_trade']}")

    # 8.6 Period-Wise Date Filter Verification Across All Registers
    today_date = nowdate()
    p_dated = get_entries(entry_type="Purchase", from_date=today_date, to_date=today_date)
    t.assert_true(isinstance(p_dated["records"], list), "Purchase entries with date range must return records list")

    it_dated = get_item_wise_register(from_date=today_date, to_date=today_date)
    t.assert_true(isinstance(it_dated["items"], list), "Item-Wise register with date range must return items list")

    out_dated = get_sales_outstanding_register(from_date=today_date, to_date=today_date)
    t.assert_true(isinstance(out_dated["records"], list), "Sales outstanding with date range must return records list")

    pmt_dated = get_payment_register(from_date=today_date, to_date=today_date)
    t.assert_true(isinstance(pmt_dated["records"], list), "Payment register with date range must return records list")

    rcp_dated = get_receipt_register(from_date=today_date, to_date=today_date)
    t.assert_true(isinstance(rcp_dated["records"], list), "Receipt register with date range must return records list")
    print("  [PASS] Period-wise date filters verified across Purchase, Sales, Item-Wise, Outstanding, Payment, and Receipt registers.")

    # 8.7 Full Voucher Retrieval Engine (Purchase, Sales, Payment, Receipt)
    fv_purch = get_full_voucher(voucher_no=p_v_no)
    t.assert_true(fv_purch["voucher_no"] == p_v_no, "Purchase full voucher number must match")
    t.assert_true(len(fv_purch["items"]) == 2, "Purchase full voucher must contain all line items")
    t.assert_true(len(fv_purch["settlement_entries"]) >= 2, "Purchase full voucher must contain settlement installment history")

    fv_sales = get_full_voucher(voucher_no=s_v_no)
    t.assert_true(fv_sales["voucher_no"] == s_v_no, "Sales full voucher number must match")
    t.assert_true(fv_sales["grand_total"] == 220500.0, "Sales full voucher grand total must match")

    fv_pmt = get_full_voucher(voucher_no=pmt_1_id)
    t.assert_true(fv_pmt["is_settlement_entry"] is True, "Payment full voucher must be marked as settlement entry")
    t.assert_true(fv_pmt["target_voucher_no"] == p_v_no, "Payment full voucher must point to linked target purchase voucher")

    fv_rcp = get_full_voucher(voucher_no=rcp_1["name"])
    t.assert_true(fv_rcp["is_settlement_entry"] is True, "Receipt full voucher must be marked as settlement entry")
    t.assert_true(fv_rcp["target_voucher_no"] == s_v_no, "Receipt full voucher must point to linked target sales voucher")
    print("  [PASS] get_full_voucher verified for Purchase, Sales, Payment, and Receipt with auto-detection & link resolution.")

    # --------------------------------------------------------------------------
    # SUITE 9: QUOTATION MODULE MASTERS & DECOUPLED CUSTOM STOCK ARCHITECTURE
    # --------------------------------------------------------------------------
    print("\n>>> SUITE 9: Quotation Module Masters & Decoupled Stock Architecture")

    q_masters = get_quotation_masters()
    t.assert_true("container_types" in q_masters, "Must return container types")
    t.assert_true("ports" in q_masters, "Must return ports")
    t.assert_true("container_expenses" in q_masters, "Must return container expenses")
    t.assert_true("port_freight_types" in q_masters, "Must return port freight types")
    t.assert_true("port_wise_freights" in q_masters, "Must return port wise freights")
    t.assert_true("stock_items" in q_masters, "Must return quotation custom stock items")

    ct_names = [ct["container_type"] for ct in q_masters["container_types"]]
    t.assert_true("20 Feet" in ct_names and "40 Feet" in ct_names, "Container types must include 20 Feet and 40 Feet")
    print(f"  [PASS] Container Type Master verified: {ct_names}")

    port_names = [p["port_name"] for p in q_masters["ports"]]
    t.assert_true("JNPT" in port_names and "PENANG" in port_names, "Ports must include JNPT and PENANG")
    print(f"  [PASS] Port Master verified: {len(port_names)} ports ({port_names})")

    t.assert_true(len(q_masters["container_expenses"]) >= 2, "Must contain port container expenses")
    print(f"  [PASS] Container Expenses Master verified: {len(q_masters['container_expenses'])} port expense matrices")

    pft_names = [pft["port_freight_name"] for pft in q_masters["port_freight_types"]]
    t.assert_true("20 JNPT" in pft_names and "40 MUNDRA" in pft_names, "Freight types must include 20 JNPT and 40 MUNDRA")
    print(f"  [PASS] Port Freight Types verified: {len(pft_names)} lanes")

    t.assert_true(len(q_masters["port_wise_freights"]) >= 2, "Must return port wise freights")
    penang_rates = [pwf for pwf in q_masters["port_wise_freights"] if pwf["port"] == "PENANG"]
    t.assert_true(len(penang_rates) > 0 and len(penang_rates[0]["rates"]) >= 6, "PENANG must have 6 ocean freight lane rates")
    print("  [PASS] Port wise Freight Master verified with 6-lane ocean freight rate matrix.")

    # Custom Stock Item isolation check
    test_q_item = "TEST-CUSTOM-QUOTATION-PRODUCT-99"
    saved_q_item = save_quotation_stock_item({
        "product_name": test_q_item,
        "sorting_number": 9,
        "notes": "Custom test export pulses",
    })
    t.assert_true(saved_q_item["product_name"] == test_q_item, "Quotation custom item saved")

    # Strict isolation verification: Must NOT exist in Brokerage Item or Broker Voucher Item
    t.assert_true(not frappe.db.exists("Item", test_q_item), "Quotation item MUST NOT exist in Brokerage Item inventory")
    t.assert_true(not frappe.db.exists("Broker Voucher Item", {"item": test_q_item}), "Quotation item MUST NOT exist in Brokerage Voucher Item table")
    print("  [PASS] Custom Quotation Item verified STRICTLY DECOUPLED from Brokerage inventory & ledgers.")

    # Cleanup test custom item
    delete_quotation_stock_item(test_q_item)
    t.assert_true(not frappe.db.exists("Quotation Stock Item", test_q_item), "Test quotation item cleaned up")
    print("  [PASS] Quotation master CRUD lifecycle verified.")

    print("\n" + "=" * 70)
    print(f"TEST SUITE COMPLETED: {t.passed} ASSERTIONS PASSED, {t.failed} FAILED")
    print("=" * 70)

    if t.failed > 0:
        raise Exception(f"Test suite failed with {t.failed} failure(s): \n" + "\n".join(t.errors))


if __name__ == "__main__":
    run_comprehensive_test_suite()
