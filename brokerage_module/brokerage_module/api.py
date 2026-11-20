import json
import frappe
import frappe.sessions
from frappe import _
from frappe.utils import flt, nowdate, getdate, now, cstr


@frappe.whitelist(methods=["GET", "POST"], allow_guest=True)
def ensure_stock_group_setup():
    """
    Ensures:
    1. Custom fields 'stock_group' and 'gst_rate' exist on 'Item' doctype.
    2. Default Stock Group 'Sugar' exists.
    3. Existing items are backfilled with default Stock Group ('Sugar') and GST rate (5.0%).
    """
    from frappe.custom.doctype.custom_field.custom_field import create_custom_fields

    custom_fields = {
        "Item": [
            {
                "fieldname": "stock_group",
                "label": "Stock Group",
                "fieldtype": "Link",
                "options": "Stock Group",
                "insert_after": "item_group",
                "in_list_view": 1,
                "in_standard_filter": 1,
            },
            {
                "fieldname": "gst_rate",
                "label": "GST Rate (%)",
                "fieldtype": "Percent",
                "default": "5.0",
                "insert_after": "stock_group",
                "in_list_view": 1,
            },
            {
                "fieldname": "hsn_code",
                "label": "HSN Code",
                "fieldtype": "Data",
                "insert_after": "gst_rate",
                "in_list_view": 1,
                "in_standard_filter": 1,
            },
        ]
    }
    if frappe.db.exists("DocType", "Item"):
        meta = frappe.get_meta("Item")
        cfields = []
        for cf in custom_fields.get("Item", []):
            if not meta.has_field(cf["fieldname"]):
                cfields.append(cf)
        if cfields:
            create_custom_fields({"Item": cfields}, update=True)
        if not frappe.db.has_column("Item", "hsn_code"):
            try:
                frappe.db.sql("ALTER TABLE `tabItem` ADD COLUMN IF NOT EXISTS `hsn_code` varchar(140) DEFAULT NULL")
                frappe.db.commit()
            except Exception:
                pass

    # Ensure default Stock Group 'Sugar' exists
    if not frappe.db.exists("Stock Group", "Sugar"):
        sg = frappe.get_doc({
            "doctype": "Stock Group",
            "stock_group_name": "Sugar",
            "default_gst_rate": 5.0,
            "is_active": 1,
            "description": "Standard Sugar Commodity Stock Group",
        })
        sg.insert(ignore_permissions=True)

    if not frappe.db.exists("Stock Group", "Edible Oil"):
        sg2 = frappe.get_doc({
            "doctype": "Stock Group",
            "stock_group_name": "Edible Oil",
            "default_gst_rate": 5.0,
            "is_active": 1,
            "description": "Edible Oil and Fats Stock Group",
        })
        sg2.insert(ignore_permissions=True)

    if not frappe.db.exists("Stock Group", "Grains"):
        sg3 = frappe.get_doc({
            "doctype": "Stock Group",
            "stock_group_name": "Grains",
            "default_gst_rate": 5.0,
            "is_active": 1,
            "description": "Grains and Pulses Stock Group",
        })
        sg3.insert(ignore_permissions=True)

    # Backfill items where stock_group, gst_rate, or hsn_code is NULL or empty
    items_updated = 0
    if frappe.db.exists("DocType", "Item"):
        has_hsn_col = frappe.db.has_column("Item", "hsn_code")
        items = frappe.get_all("Item", fields=["name", "item_name", "stock_group", "gst_rate"])
        for it in items:
            to_update = {}
            if not it.get("stock_group"):
                to_update["stock_group"] = "Sugar"
            if it.get("gst_rate") is None or flt(it.get("gst_rate")) == 0:
                to_update["gst_rate"] = 5.0
            if has_hsn_col:
                curr_hsn = frappe.db.get_value("Item", it["name"], "hsn_code")
                if not curr_hsn:
                    name_l = (it.get("item_name") or it.get("name") or "").lower()
                    if "almond" in name_l or "badam" in name_l:
                        to_update["hsn_code"] = "0802"
                    elif "oil" in name_l:
                        to_update["hsn_code"] = "1507"
                    elif "jaggery" in name_l or "gur" in name_l:
                        to_update["hsn_code"] = "1701"
                    else:
                        to_update["hsn_code"] = "1701"
            if to_update:
                frappe.db.set_value("Item", it["name"], to_update, update_modified=False)
                items_updated += 1

    frappe.db.commit()
    return {"status": "success", "items_updated": items_updated}


def get_item_hsn(item_code):
    """Safely retrieves the HSN code for an item, falling back to gst_hsn_code or empty string if absent."""
    if not item_code or not frappe.db.exists("DocType", "Item"):
        return ""
    if frappe.db.has_column("Item", "hsn_code"):
        return frappe.db.get_value("Item", item_code, "hsn_code") or ""
    elif frappe.db.has_column("Item", "gst_hsn_code"):
        return frappe.db.get_value("Item", item_code, "gst_hsn_code") or ""
    return ""


@frappe.whitelist(methods=["GET", "POST"], allow_guest=True)
def get_stock_groups(query=None, limit=100):
    """
    Returns active Stock Groups with their default GST rate and item counts.
    """
    query = (query if query is not None else (frappe.form_dict.get("query") or "")).strip()
    limit = int(limit or frappe.form_dict.get("limit") or 100)
    filters = {"is_active": 1}
    or_filters = []
    if query:
        or_filters = [
            ["stock_group_name", "like", f"%{query}%"],
            ["name", "like", f"%{query}%"],
        ]
    records = frappe.get_all(
        "Stock Group",
        filters=filters,
        or_filters=or_filters if query else None,
        fields=["name", "stock_group_name", "default_gst_rate", "is_active", "description"],
        order_by="stock_group_name asc",
        limit=limit,
    )
    for r in records:
        r["item_count"] = frappe.db.count("Item", {"stock_group": r.name})
    return records


@frappe.whitelist(methods=["POST"], allow_guest=True)
def save_stock_group(data=None):
    """
    Creates or updates a Stock Group master.
    """
    if isinstance(data, str):
        payload = json.loads(data)
    else:
        payload = data or frappe.form_dict

    name = payload.get("name") or payload.get("stock_group_name")
    if not name:
        frappe.throw(_("Stock Group Name is required."))

    if frappe.db.exists("Stock Group", name):
        doc = frappe.get_doc("Stock Group", name)
    else:
        doc = frappe.new_doc("Stock Group")
        doc.stock_group_name = payload.get("stock_group_name") or name

    doc.default_gst_rate = flt(payload.get("default_gst_rate") or 5.0)
    doc.is_active = 1 if payload.get("is_active") in (1, "1", True, None) else 0
    doc.description = payload.get("description") or ""

    doc.save(ignore_permissions=True)
    frappe.db.commit()
    return doc.as_dict()


@frappe.whitelist(methods=["GET", "POST"], allow_guest=True)
def get_items(query=None, stock_group=None, limit=100):
    """
    Returns items with stock_group, gst_rate, hsn_code, and stock_uom.
    """
    query = (query if query is not None else (frappe.form_dict.get("query") or "")).strip()
    stock_group = stock_group or frappe.form_dict.get("stock_group")
    limit = int(limit or frappe.form_dict.get("limit") or 100)

    filters = {}
    if frappe.db.has_column("Item", "disabled"):
        filters["disabled"] = 0
    if stock_group and frappe.db.has_column("Item", "stock_group"):
        filters["stock_group"] = stock_group

    has_hsn = frappe.db.has_column("Item", "hsn_code")

    or_filters = []
    if query:
        or_filters = [["name", "like", f"%{query}%"]]
        if frappe.db.has_column("Item", "item_name"):
            or_filters.append(["item_name", "like", f"%{query}%"])
        if frappe.db.has_column("Item", "item_code"):
            or_filters.append(["item_code", "like", f"%{query}%"])
        if has_hsn:
            or_filters.append(["hsn_code", "like", f"%{query}%"])

    candidate_fields = ["item_code", "item_name", "item_group", "stock_uom", "stock_group", "gst_rate", "standard_rate", "description", "hsn_code"]
    fields = ["name"] + [f for f in candidate_fields if frappe.db.has_column("Item", f)]
    order_by = "item_name asc" if frappe.db.has_column("Item", "item_name") else "name asc"

    records = frappe.get_all(
        "Item",
        filters=filters,
        or_filters=or_filters if query else None,
        fields=fields,
        order_by=order_by,
        limit=limit,
    )
    for r in records:
        if not r.get("item_name"):
            r["item_name"] = r.get("item_code") or r.get("name")
        if not r.get("stock_group"):
            r["stock_group"] = "Sugar"
        if r.get("gst_rate") is None:
            r["gst_rate"] = 5.0
        if not r.get("hsn_code"):
            if frappe.db.has_column("Item", "gst_hsn_code"):
                r["hsn_code"] = frappe.db.get_value("Item", r["name"], "gst_hsn_code") or ""
            if not r.get("hsn_code"):
                name_l = (r.get("item_name") or r.get("item_code") or "").lower()
                r["hsn_code"] = "0802" if "almond" in name_l else ("1507" if "oil" in name_l else "1701")
    return records


@frappe.whitelist(methods=["POST"], allow_guest=True)
def save_item(data=None):
    """
    Creates or updates an Item master with stock_group, gst_rate, hsn_code, stock_uom, and standard_rate.
    """
    if isinstance(data, str):
        payload = json.loads(data)
    else:
        payload = data or frappe.form_dict

    item_code = payload.get("item_code") or payload.get("name") or payload.get("item_name")
    if not item_code:
        frappe.throw(_("Item Name / Code is required."))

    if frappe.db.exists("Item", item_code):
        doc = frappe.get_doc("Item", item_code)
    else:
        doc = frappe.new_doc("Item")
        doc.item_code = item_code

    doc.item_name = payload.get("item_name") or item_code
    doc.stock_uom = payload.get("stock_uom") or "Quintal"

    # Stock Group Assignment
    stock_group = payload.get("stock_group") or "Sugar"
    if not frappe.db.exists("Stock Group", stock_group):
        sg = frappe.get_doc({
            "doctype": "Stock Group",
            "stock_group_name": stock_group,
            "default_gst_rate": flt(payload.get("gst_rate") or 5.0),
            "is_active": 1,
        })
        sg.insert(ignore_permissions=True)
    doc.stock_group = stock_group

    # GST Rate
    if payload.get("gst_rate") is not None and str(payload.get("gst_rate")).strip() != "":
        doc.gst_rate = flt(payload.get("gst_rate"))
    else:
        default_gst = frappe.db.get_value("Stock Group", stock_group, "default_gst_rate")
        doc.gst_rate = flt(default_gst) if default_gst is not None else 5.0

    # HSN Code
    hsn_code = payload.get("hsn_code") or payload.get("gst_hsn_code")
    if hsn_code is not None and str(hsn_code).strip():
        hsn_str = str(hsn_code).strip()
        if frappe.db.has_column("Item", "hsn_code"):
            doc.hsn_code = hsn_str
        if frappe.db.has_column("Item", "gst_hsn_code"):
            doc.gst_hsn_code = hsn_str
    elif not doc.get("hsn_code"):
        name_lower = (doc.item_name or doc.item_code or "").lower()
        default_hsn = "0802" if "almond" in name_lower else ("1507" if "oil" in name_lower else "1701")
        if frappe.db.has_column("Item", "hsn_code"):
            doc.hsn_code = default_hsn

    if payload.get("standard_rate"):
        doc.standard_rate = flt(payload.get("standard_rate"))

    if payload.get("description"):
        doc.description = payload.get("description")

    # Item group fallback for ERPNext Item validation
    if not doc.item_group and frappe.db.exists("DocType", "Item Group"):
        default_ig = frappe.db.get_value("Item Group", "Products", "name") or frappe.db.get_value("Item Group", "All Item Groups", "name")
        if not default_ig:
            default_ig = frappe.get_all("Item Group", pluck="name", limit=1)
            default_ig = default_ig[0] if default_ig else "All Item Groups"
        doc.item_group = default_ig

    doc.flags.ignore_permissions = True
    doc.save()
    frappe.db.commit()
    return doc.as_dict()
    return doc.as_dict()


@frappe.whitelist(methods=["GET", "POST"], allow_guest=True)
def get_boot():
    """
    Returns initial boot information for the Brokerage Desk Vue app.
    """
    try:
        ensure_stock_group_setup()
    except Exception as e:
        frappe.log_error(f"ensure_stock_group_setup error: {e}", "Brokerage Module Setup")

    user = frappe.session.user
    user_info = frappe.db.get_value(
        "User", user, ["full_name", "user_image", "email"], as_dict=True
    ) or {}

    roles = frappe.get_roles(user)
    companies = frappe.get_all(
        "Company", fields=["name", "company_name", "default_currency"], ignore_permissions=True
    ) if frappe.db.exists("DocType", "Company") else []
    default_company = frappe.defaults.get_user_default("company") or (companies[0].name if companies else "")

    try:
        csrf_token = frappe.sessions.get_csrf_token()
    except Exception:
        csrf_token = getattr(frappe.session, "csrf_token", "") or ""

    return {
        "user": user,
        "full_name": user_info.get("full_name") or user,
        "user_image": user_info.get("user_image"),
        "roles": roles,
        "companies": companies,
        "default_company": default_company,
        "csrf_token": csrf_token,
        "today": nowdate(),
        "dollar_rate": get_dollar_rate(),
    }


@frappe.whitelist(methods=["GET", "POST"], allow_guest=True)
def search_entities(doctype=None, query=None, limit=30, for_purchase=None, for_sales=None, **kwargs):
    """
    Typeahead search for Broker, Supplier, Customer, Item.
    Supports filtering brokers by applicable_for_purchase or applicable_for_sales.
    """
    doctype = doctype or frappe.form_dict.get("doctype") or kwargs.get("doctype")
    query = (query if query is not None else (frappe.form_dict.get("query") or kwargs.get("query") or "")).strip()
    limit = int(limit or frappe.form_dict.get("limit") or kwargs.get("limit") or 30)

    if for_purchase is None:
        for_purchase = frappe.form_dict.get("for_purchase")
    if for_purchase is None and "for_purchase" in kwargs:
        for_purchase = kwargs.get("for_purchase")

    if for_sales is None:
        for_sales = frappe.form_dict.get("for_sales")
    if for_sales is None and "for_sales" in kwargs:
        for_sales = kwargs.get("for_sales")

    if not doctype:
        return []

    if doctype not in ("Broker", "Brokers") and not frappe.db.exists("DocType", doctype):
        return []

    filters = {}
    if doctype in ("Broker", "Brokers"):
        target_doctype = "Brokers" if frappe.db.exists("DocType", "Brokers") else "Broker"
        filters["status"] = "Active"
        if for_purchase in (1, "1", True, "true"):
            filters["applicable_for_purchase"] = 1
        elif for_purchase in (0, "0", False, "false"):
            filters["applicable_for_purchase"] = 0

        if for_sales in (1, "1", True, "true"):
            filters["applicable_for_sales"] = 1
        elif for_sales in (0, "0", False, "false"):
            filters["applicable_for_sales"] = 0

        fields = [
            "name",
            "broker_name",
            "mobile_no",
            "city",
            "state",
            "status",
            "applicable_for_purchase",
            "applicable_for_sales",
        ]
        or_filters = []
        if query:
            or_filters = [
                ["broker_name", "like", f"%{query}%"],
                ["name", "like", f"%{query}%"],
                ["mobile_no", "like", f"%{query}%"],
                ["city", "like", f"%{query}%"],
            ]

        records = frappe.get_all(
            target_doctype,
            filters=filters,
            or_filters=or_filters if query else None,
            fields=fields,
            limit=limit,
            order_by="broker_name asc",
        )
        return [
            {
                "id": r.name,
                "name": r.name,
                "label": r.broker_name or r.name,
                "broker_name": r.broker_name or r.name,
                "mobile_no": r.mobile_no or "",
                "city": r.city or "",
                "state": r.get("state") or "",
                "status": r.get("status") or "Active",
                "sub": f"{r.city or ''} {r.mobile_no or ''}".strip(),
                "applicable_for_purchase": r.applicable_for_purchase,
                "applicable_for_sales": r.applicable_for_sales,
            }
            for r in records
        ]

    elif doctype == "Supplier":
        candidate_fields = ["supplier_name", "supplier_group"]
        fields = ["name"] + [f for f in candidate_fields if frappe.db.has_column("Supplier", f)]
        or_filters = []
        if query:
            or_filters = [["name", "like", f"%{query}%"]]
            if frappe.db.has_column("Supplier", "supplier_name"):
                or_filters.append(["supplier_name", "like", f"%{query}%"])
        order_by = "supplier_name asc" if frappe.db.has_column("Supplier", "supplier_name") else "name asc"
        records = frappe.get_all(
            "Supplier",
            or_filters=or_filters if query else None,
            fields=fields,
            limit=limit,
            order_by=order_by,
        )
        return [
            {
                "id": r.name,
                "name": r.name,
                "label": r.get("supplier_name") or r.name,
                "sub": r.get("supplier_group") or "",
            }
            for r in records
        ]

    elif doctype == "Customer":
        candidate_fields = ["customer_name", "customer_group"]
        fields = ["name"] + [f for f in candidate_fields if frappe.db.has_column("Customer", f)]
        or_filters = []
        if query:
            or_filters = [["name", "like", f"%{query}%"]]
            if frappe.db.has_column("Customer", "customer_name"):
                or_filters.append(["customer_name", "like", f"%{query}%"])
        order_by = "customer_name asc" if frappe.db.has_column("Customer", "customer_name") else "name asc"
        records = frappe.get_all(
            "Customer",
            or_filters=or_filters if query else None,
            fields=fields,
            limit=limit,
            order_by=order_by,
        )
        return [
            {
                "id": r.name,
                "name": r.name,
                "label": r.get("customer_name") or r.name,
                "sub": r.get("customer_group") or "",
            }
            for r in records
        ]

    elif doctype in ("Stock Group", "stock_group"):
        fields = ["name", "stock_group_name", "default_gst_rate", "description"]
        or_filters = []
        if query:
            or_filters = [
                ["stock_group_name", "like", f"%{query}%"],
                ["name", "like", f"%{query}%"],
            ]
        records = frappe.get_all(
            "Stock Group",
            filters={"is_active": 1},
            or_filters=or_filters if query else None,
            fields=fields,
            limit=limit,
            order_by="stock_group_name asc",
        )
        return [
            {
                "id": r.name,
                "name": r.name,
                "label": r.stock_group_name or r.name,
                "sub": f"Default GST: {flt(r.default_gst_rate or 5.0)}%",
                "default_gst_rate": flt(r.default_gst_rate or 5.0),
            }
            for r in records
        ]

    elif doctype == "Item":
        has_hsn = frappe.db.has_column("Item", "hsn_code")
        candidate_fields = ["item_name", "item_group", "stock_uom", "stock_group", "gst_rate", "hsn_code"]
        fields = ["name"] + [f for f in candidate_fields if frappe.db.has_column("Item", f)]
        or_filters = []
        if query:
            or_filters = [["name", "like", f"%{query}%"]]
            if frappe.db.has_column("Item", "item_name"):
                or_filters.append(["item_name", "like", f"%{query}%"])
            if has_hsn:
                or_filters.append(["hsn_code", "like", f"%{query}%"])

        item_filters = {}
        if frappe.db.has_column("Item", "disabled"):
            item_filters["disabled"] = 0

        order_by = "item_name asc" if frappe.db.has_column("Item", "item_name") else "name asc"
        records = frappe.get_all(
            "Item",
            filters=item_filters,
            or_filters=or_filters if query else None,
            fields=fields,
            limit=limit,
            order_by=order_by,
        )
        return [
            {
                "id": r.name,
                "name": r.name,
                "label": r.get("item_name") or r.name,
                "sub": f"Group: {r.get('stock_group') or 'Sugar'} | HSN: {r.get('hsn_code') or '—'} | {r.get('stock_uom') or 'Qtl'} | GST: {flt(r.get('gst_rate') if r.get('gst_rate') is not None else 5.0)}%",
                "uom": r.get("stock_uom") or "Quintal",
                "stock_group": r.get("stock_group") or "Sugar",
                "gst_rate": flt(r.get("gst_rate") if r.get("gst_rate") is not None else 5.0),
                "hsn_code": r.get("hsn_code") or "",
            }
            for r in records
        ]

    return []


@frappe.whitelist(methods=["GET", "POST"], allow_guest=True)
def get_all_brokers(query=None, limit=200):
    """
    Returns full broker list with pre-calculated purchase and sales rule counts.
    Extremely fast single-query execution.
    """
    target_dt = "Brokers" if frappe.db.exists("DocType", "Brokers") else "Broker"
    table_name = f"`tab{target_dt}`"

    query = (query if query is not None else (frappe.form_dict.get("query") or "")).strip()
    limit = int(limit or frappe.form_dict.get("limit") or 200)

    where_clauses = ["b.status = 'Active'"]
    values = {}
    if query:
        where_clauses.append("(b.broker_name LIKE %(q)s OR b.name LIKE %(q)s OR b.mobile_no LIKE %(q)s OR b.city LIKE %(q)s)")
        values["q"] = f"%{query}%"

    where_sql = " AND ".join(where_clauses)
    if where_sql:
        where_sql = f"WHERE {where_sql}"

    sql = f"""
        SELECT 
            b.name,
            b.broker_name,
            b.mobile_no,
            b.email,
            b.city,
            b.state,
            b.status,
            b.applicable_for_purchase,
            b.applicable_for_sales,
            COALESCE(p.p_count, 0) AS purchase_rules_count,
            COALESCE(s.s_count, 0) AS sales_rules_count
        FROM {table_name} b
        LEFT JOIN (
            SELECT parent, COUNT(*) AS p_count 
            FROM `tabBroker Rate Item` 
            WHERE parentfield = 'purchase_brokerage_rules' 
            GROUP BY parent
        ) p ON p.parent = b.name
        LEFT JOIN (
            SELECT parent, COUNT(*) AS s_count 
            FROM `tabBroker Rate Item` 
            WHERE parentfield = 'sales_brokerage_rules' 
            GROUP BY parent
        ) s ON s.parent = b.name
        {where_sql}
        ORDER BY b.broker_name ASC
        LIMIT {limit}
    """
    records = frappe.db.sql(sql, values, as_dict=True)
    for r in records:
        r["id"] = r["name"]
        r["label"] = r["broker_name"] or r["name"]
        r["sub"] = f"{r.get('city') or ''} {r.get('mobile_no') or ''}".strip()
    return records


@frappe.whitelist(methods=["GET", "POST"], allow_guest=True)
def get_broker_details(broker=None):
    """
    Returns broker info including purchase_brokerage_rules and sales_brokerage_rules child rows.
    """
    broker_id = broker or frappe.form_dict.get("broker")
    if not broker_id:
        frappe.throw(_("Broker identifier is required."))

    target_dt = "Brokers" if (frappe.db.exists("Brokers", broker_id) or not frappe.db.exists("DocType", "Broker")) else "Broker"
    doc = frappe.get_doc(target_dt, broker_id)
    return {
        "name": doc.name,
        "broker_name": doc.broker_name,
        "mobile_no": doc.mobile_no,
        "city": doc.city,
        "state": doc.state,
        "status": doc.status,
        "applicable_for_purchase": getattr(doc, "applicable_for_purchase", 1),
        "applicable_for_sales": getattr(doc, "applicable_for_sales", 1),
        "purchase_brokerage_rules": [
            {
                "stock_group": r.stock_group,
                "stock_group_name": r.stock_group_name or (frappe.db.get_value("Stock Group", r.stock_group, "stock_group_name") if r.stock_group else "") or r.stock_group,
                "item": r.item,
                "item_name": r.item_name,
                "brokerage_method": r.brokerage_method,
                "percentage": flt(r.percentage),
                "per_bag": flt(r.per_bag),
                "per_quintal": flt(r.per_quintal),
                "remarks": r.remarks,
            }
            for r in doc.get("purchase_brokerage_rules", [])
        ],
        "sales_brokerage_rules": [
            {
                "stock_group": r.stock_group,
                "stock_group_name": r.stock_group_name or (frappe.db.get_value("Stock Group", r.stock_group, "stock_group_name") if r.stock_group else "") or r.stock_group,
                "item": r.item,
                "item_name": r.item_name,
                "brokerage_method": r.brokerage_method,
                "percentage": flt(r.percentage),
                "per_bag": flt(r.per_bag),
                "per_quintal": flt(r.per_quintal),
                "remarks": r.remarks,
            }
            for r in doc.get("sales_brokerage_rules", [])
        ],
    }


@frappe.whitelist(methods=["POST"], allow_guest=True)
def save_broker(data=None):
    """
    Creates or updates a Broker master in the dedicated Brokers doctype (Brokerage Module).
    """
    if isinstance(data, str):
        payload = json.loads(data)
    else:
        payload = data or frappe.form_dict

    name = payload.get("name")
    if name and frappe.db.exists("Brokers", name):
        doc = frappe.get_doc("Brokers", name)
    elif name and frappe.db.exists("Broker", name):
        doc = frappe.get_doc("Broker", name)
    else:
        doc = frappe.new_doc("Brokers")

    doc.broker_name = payload.get("broker_name")
    doc.mobile_no = payload.get("mobile_no")
    doc.city = payload.get("city")
    doc.state = payload.get("state")
    doc.status = payload.get("status") or "Active"
    doc.applicable_for_purchase = 1 if payload.get("applicable_for_purchase") in (1, "1", True) else 0
    doc.applicable_for_sales = 1 if payload.get("applicable_for_sales") in (1, "1", True) else 0

    # Sync child tables
    doc.set("purchase_brokerage_rules", [])
    if doc.applicable_for_purchase:
        for r in payload.get("purchase_brokerage_rules", []):
            stk_grp = r.get("stock_group")
            itm = r.get("item")
            if not stk_grp and not itm:
                continue
            if not stk_grp and itm:
                stk_grp = frappe.db.get_value("Item", itm, "stock_group") or "Sugar"

            stk_grp_name = r.get("stock_group_name")
            if stk_grp and not stk_grp_name:
                stk_grp_name = frappe.db.get_value("Stock Group", stk_grp, "stock_group_name") or stk_grp

            method = r.get("brokerage_method") or "Percentage"
            pct = flt(r.get("percentage") or 0)
            bag = flt(r.get("per_bag") or 0)
            qtl = flt(r.get("per_quintal") or 0)
            # Enforce mutual exclusivity
            if method == "Percentage":
                bag, qtl = 0, 0
            elif method == "Per Bag":
                pct, qtl = 0, 0
            elif method == "Per Quintal":
                pct, bag = 0, 0

            doc.append("purchase_brokerage_rules", {
                "stock_group": stk_grp,
                "stock_group_name": stk_grp_name,
                "item": itm,
                "item_name": r.get("item_name") or (frappe.db.get_value("Item", itm, "item_name") if itm else ""),
                "brokerage_method": method,
                "percentage": pct,
                "per_bag": bag,
                "per_quintal": qtl,
                "remarks": r.get("remarks"),
            })

    doc.set("sales_brokerage_rules", [])
    if doc.applicable_for_sales:
        for r in payload.get("sales_brokerage_rules", []):
            stk_grp = r.get("stock_group")
            itm = r.get("item")
            if not stk_grp and not itm:
                continue
            if not stk_grp and itm:
                stk_grp = frappe.db.get_value("Item", itm, "stock_group") or "Sugar"

            stk_grp_name = r.get("stock_group_name")
            if stk_grp and not stk_grp_name:
                stk_grp_name = frappe.db.get_value("Stock Group", stk_grp, "stock_group_name") or stk_grp

            method = r.get("brokerage_method") or "Percentage"
            pct = flt(r.get("percentage") or 0)
            bag = flt(r.get("per_bag") or 0)
            qtl = flt(r.get("per_quintal") or 0)
            # Enforce mutual exclusivity
            if method == "Percentage":
                bag, qtl = 0, 0
            elif method == "Per Bag":
                pct, qtl = 0, 0
            elif method == "Per Quintal":
                pct, bag = 0, 0

            doc.append("sales_brokerage_rules", {
                "stock_group": stk_grp,
                "stock_group_name": stk_grp_name,
                "item": itm,
                "item_name": r.get("item_name") or (frappe.db.get_value("Item", itm, "item_name") if itm else ""),
                "brokerage_method": method,
                "percentage": pct,
                "per_bag": bag,
                "per_quintal": qtl,
                "remarks": r.get("remarks"),
            })

    doc.save()
    frappe.db.commit()
    return get_broker_details(doc.name)


@frappe.whitelist(methods=["GET", "POST"], allow_guest=True)
def get_broker_item_rate(broker=None, item=None, stock_group=None, entry_type="Purchase", posting_date=None):
    """
    Core business rule lookup:
    When broker and item (or stock group) are chosen, automatically find the configured rate and method.
    Search order:
    1. Active date-wise Broker Rate Configuration (<= posting_date, sorted DESC) by Stock Group (or item)
    2. Broker master table (purchase_brokerage_rules or sales_brokerage_rules) by Stock Group (or item)
    Also returns resolved GST rate and CGST/SGST breakdown.
    """
    broker = broker or frappe.form_dict.get("broker")
    item = item or frappe.form_dict.get("item")
    stock_group = stock_group or frappe.form_dict.get("stock_group")
    entry_type = (entry_type or frappe.form_dict.get("entry_type") or "Purchase").strip().capitalize()
    posting_date = posting_date or frappe.form_dict.get("posting_date") or nowdate()

    if not broker:
        return {"found": False}

    gst_rate = 5.0
    # Resolve Stock Group and GST from Item if item is supplied
    if item and frappe.db.exists("Item", item):
        it_data = frappe.db.get_value("Item", item, ["stock_group", "gst_rate"], as_dict=True) or {}
        if not stock_group and it_data.get("stock_group"):
            stock_group = it_data.get("stock_group")
        if it_data.get("gst_rate") is not None and flt(it_data.get("gst_rate")) > 0:
            gst_rate = flt(it_data.get("gst_rate"))

    if not stock_group:
        stock_group = "Sugar"

    # If gst_rate is still default 5.0, check stock_group default_gst_rate
    if frappe.db.exists("Stock Group", stock_group):
        sg_gst = frappe.db.get_value("Stock Group", stock_group, "default_gst_rate")
        if sg_gst is not None and (gst_rate == 5.0 or gst_rate == 0):
            gst_rate = flt(sg_gst)

    cgst_rate = round(gst_rate / 2.0, 4)
    sgst_rate = round(gst_rate / 2.0, 4)
    stock_group_name = frappe.db.get_value("Stock Group", stock_group, "stock_group_name") or stock_group

    table_field = "purchase_brokerage_rules" if entry_type == "Purchase" else "sales_brokerage_rules"

    # 1. Search in date-wise Broker Rate Configuration
    config_records = frappe.get_all(
        "Broker Rate Configuration",
        filters={
            "broker": broker,
            "status": "Active",
            "effective_date": ["<=", posting_date],
        },
        fields=["name", "effective_date"],
        order_by="effective_date desc",
        limit=1,
    )

    if config_records:
        cfg_name = config_records[0].name
        # Match by stock_group first
        child_rows = frappe.get_all(
            "Broker Rate Item",
            filters={
                "parent": cfg_name,
                "parentfield": table_field,
                "stock_group": stock_group,
            },
            fields=["stock_group", "stock_group_name", "item", "item_name", "brokerage_method", "percentage", "per_bag", "per_quintal"],
            limit=1,
        )
        # Fallback match by item
        if not child_rows and item:
            child_rows = frappe.get_all(
                "Broker Rate Item",
                filters={
                    "parent": cfg_name,
                    "parentfield": table_field,
                    "item": item,
                },
                fields=["stock_group", "stock_group_name", "item", "item_name", "brokerage_method", "percentage", "per_bag", "per_quintal"],
                limit=1,
            )

        if child_rows:
            r = child_rows[0]
            method = r.brokerage_method or "Percentage"
            rate_val = flt(r.percentage) if method == "Percentage" else (flt(r.per_bag) if method == "Per Bag" else flt(r.per_quintal))
            return {
                "found": True,
                "broker": broker,
                "item": item,
                "stock_group": stock_group,
                "stock_group_name": r.stock_group_name or stock_group_name,
                "brokerage_method": method,
                "rate": rate_val,
                "percentage": flt(r.percentage),
                "per_bag": flt(r.per_bag),
                "per_quintal": flt(r.per_quintal),
                "gst_rate": gst_rate,
                "cgst_rate": cgst_rate,
                "sgst_rate": sgst_rate,
                "source": f"Rate Card ({cfg_name})",
            }

    # 2. Search in Broker Master direct child tables
    # Match by stock_group first
    child_rows = frappe.get_all(
        "Broker Rate Item",
        filters={
            "parent": broker,
            "parentfield": table_field,
            "stock_group": stock_group,
        },
        fields=["stock_group", "stock_group_name", "item", "item_name", "brokerage_method", "percentage", "per_bag", "per_quintal"],
        limit=1,
    )
    # Fallback match by item
    if not child_rows and item:
        child_rows = frappe.get_all(
            "Broker Rate Item",
            filters={
                "parent": broker,
                "parentfield": table_field,
                "item": item,
            },
            fields=["stock_group", "stock_group_name", "item", "item_name", "brokerage_method", "percentage", "per_bag", "per_quintal"],
            limit=1,
        )

    if child_rows:
        r = child_rows[0]
        method = r.brokerage_method or "Percentage"
        rate_val = flt(r.percentage) if method == "Percentage" else (flt(r.per_bag) if method == "Per Bag" else flt(r.per_quintal))
        return {
            "found": True,
            "broker": broker,
            "item": item,
            "stock_group": stock_group,
            "stock_group_name": r.stock_group_name or stock_group_name,
            "brokerage_method": method,
            "rate": rate_val,
            "percentage": flt(r.percentage),
            "per_bag": flt(r.per_bag),
            "per_quintal": flt(r.per_quintal),
            "gst_rate": gst_rate,
            "cgst_rate": cgst_rate,
            "sgst_rate": sgst_rate,
            "source": f"Broker Master ({broker})",
        }

    return {
        "found": False,
        "broker": broker,
        "item": item,
        "stock_group": stock_group,
        "stock_group_name": stock_group_name,
        "gst_rate": gst_rate,
        "cgst_rate": cgst_rate,
        "sgst_rate": sgst_rate,
    }


@frappe.whitelist(methods=["POST"], allow_guest=True)
def save_rate_configuration(data=None):
    """
    Creates or updates a date-wise Broker Rate Configuration.
    Supports stock_group rules as well as item rules.
    """
    if isinstance(data, str):
        payload = json.loads(data)
    else:
        payload = data or frappe.form_dict

    name = payload.get("name")
    if name and frappe.db.exists("Broker Rate Configuration", name):
        doc = frappe.get_doc("Broker Rate Configuration", name)
    else:
        doc = frappe.new_doc("Broker Rate Configuration")

    doc.effective_date = payload.get("effective_date") or nowdate()
    doc.broker = payload.get("broker")
    doc.status = payload.get("status") or "Active"
    doc.remarks = payload.get("remarks")
    doc.sync_broker_flags()

    doc.set("purchase_brokerage_rules", [])
    if doc.applicable_for_purchase:
        for r in payload.get("purchase_brokerage_rules", []):
            stk_grp = r.get("stock_group")
            itm = r.get("item")
            if not stk_grp and not itm:
                continue
            if not stk_grp and itm:
                stk_grp = frappe.db.get_value("Item", itm, "stock_group") or "Sugar"

            stk_grp_name = r.get("stock_group_name")
            if stk_grp and not stk_grp_name:
                stk_grp_name = frappe.db.get_value("Stock Group", stk_grp, "stock_group_name") or stk_grp

            method = r.get("brokerage_method") or "Percentage"
            pct = flt(r.get("percentage") or 0)
            bag = flt(r.get("per_bag") or 0)
            qtl = flt(r.get("per_quintal") or 0)
            if method == "Percentage":
                bag, qtl = 0, 0
            elif method == "Per Bag":
                pct, qtl = 0, 0
            elif method == "Per Quintal":
                pct, bag = 0, 0

            doc.append("purchase_brokerage_rules", {
                "stock_group": stk_grp,
                "stock_group_name": stk_grp_name,
                "item": itm,
                "item_name": r.get("item_name") or (frappe.db.get_value("Item", itm, "item_name") if itm else ""),
                "brokerage_method": method,
                "percentage": pct,
                "per_bag": bag,
                "per_quintal": qtl,
                "remarks": r.get("remarks"),
            })

    doc.set("sales_brokerage_rules", [])
    if doc.applicable_for_sales:
        for r in payload.get("sales_brokerage_rules", []):
            stk_grp = r.get("stock_group")
            itm = r.get("item")
            if not stk_grp and not itm:
                continue
            if not stk_grp and itm:
                stk_grp = frappe.db.get_value("Item", itm, "stock_group") or "Sugar"

            stk_grp_name = r.get("stock_group_name")
            if stk_grp and not stk_grp_name:
                stk_grp_name = frappe.db.get_value("Stock Group", stk_grp, "stock_group_name") or stk_grp

            method = r.get("brokerage_method") or "Percentage"
            pct = flt(r.get("percentage") or 0)
            bag = flt(r.get("per_bag") or 0)
            qtl = flt(r.get("per_quintal") or 0)
            if method == "Percentage":
                bag, qtl = 0, 0
            elif method == "Per Bag":
                pct, qtl = 0, 0
            elif method == "Per Quintal":
                pct, bag = 0, 0

            doc.append("sales_brokerage_rules", {
                "stock_group": stk_grp,
                "stock_group_name": stk_grp_name,
                "item": itm,
                "item_name": r.get("item_name") or (frappe.db.get_value("Item", itm, "item_name") if itm else ""),
                "brokerage_method": method,
                "percentage": pct,
                "per_bag": bag,
                "per_quintal": qtl,
                "remarks": r.get("remarks"),
            })

    doc.save()
    frappe.db.commit()
    return doc.as_dict()


@frappe.whitelist(methods=["GET", "POST"], allow_guest=True)
def get_rate_configurations(broker=None, limit=50):
    filters = {}
    if broker:
        filters["broker"] = broker
    records = frappe.get_all(
        "Broker Rate Configuration",
        filters=filters,
        fields=["name", "effective_date", "broker", "broker_name", "applicable_for_purchase", "applicable_for_sales", "status"],
        order_by="effective_date desc, creation desc",
        limit=int(limit or 50),
    )
    for r in records:
        if not r.get("broker_name") and r.get("broker"):
            r["broker_name"] = frappe.db.get_value("Brokers", r["broker"], "broker_name") or frappe.db.get_value("Broker", r["broker"], "broker_name") or r["broker"]
        r["purchase_rules_count"] = frappe.db.count("Broker Rate Item", {"parent": r.name, "parentfield": "purchase_brokerage_rules"})
        r["sales_rules_count"] = frappe.db.count("Broker Rate Item", {"parent": r.name, "parentfield": "sales_brokerage_rules"})
    return records


@frappe.whitelist(methods=["POST"], allow_guest=True)
def save_purchase_entry(data=None):
    """
    Submits a new Broker Purchase Entry with computed brokerage and GST.
    Supports both single-item and multi-item voucher payloads.
    """
    if isinstance(data, str):
        payload = json.loads(data)
    else:
        payload = data or frappe.form_dict

    doc = frappe.new_doc("Broker Purchase Entry")
    doc.posting_date = payload.get("posting_date") or nowdate()
    comp = payload.get("company") or frappe.defaults.get_user_default("company")
    if not comp and frappe.db.exists("DocType", "Company"):
        comps = frappe.get_all("Company", pluck="name")
        comp = comps[0] if comps else None
    doc.company = comp or "Default Company"
    doc.broker = payload.get("broker")
    b_name = payload.get("broker_name") or frappe.db.get_value("Brokers", doc.broker, "broker_name")
    if not b_name and frappe.db.exists("DocType", "Broker"):
        b_name = frappe.db.get_value("Broker", doc.broker, "broker_name")
    doc.broker_name = b_name or doc.broker
    doc.remarks = payload.get("remarks")

    s_name = payload.get("supplier_name") or payload.get("party_name") or payload.get("supplier")
    if s_name:
        if frappe.db.has_column("Broker Purchase Entry", "supplier_name"):
            doc.supplier_name = s_name
        if frappe.db.has_column("Broker Purchase Entry", "supplier"):
            doc.supplier = payload.get("supplier") or s_name
    if payload.get("ref_no"):
        ref = payload.get("ref_no")
        doc.remarks = f"Ref: {ref} | {doc.remarks}" if doc.remarks else f"Ref: {ref}"

    items_list = payload.get("items")
    if items_list and isinstance(items_list, list) and len(items_list) > 0:
        first = items_list[0]
        doc.item = first.get("item")
        all_item_names = [it.get("item_name") or (frappe.db.get_value("Item", it.get("item"), "item_name") if it.get("item") else "") or it.get("item") for it in items_list if it.get("item")]
        doc.item_name = ", ".join(dict.fromkeys(filter(None, all_item_names))) or (first.get("item_name") or doc.item)
        all_groups = [it.get("stock_group") or (frappe.db.get_value("Item", it.get("item"), "stock_group") if it.get("item") else "") for it in items_list if it.get("item")]
        doc.stock_group = ", ".join(dict.fromkeys(filter(None, all_groups))) or "Sugar"
        doc.quantity = flt(sum(flt(it.get("quantity")) for it in items_list))
        doc.bags = flt(sum(flt(it.get("bags") or (flt(it.get("quantity")) * 2.0)) for it in items_list))
        doc.rate = flt(first.get("rate"))
        doc.brokerage_method = first.get("brokerage_method") or "Percentage"
        doc.brokerage_rate = flt(first.get("brokerage_rate"))

        for it in items_list:
            item_doc_hsn = get_item_hsn(it.get("item")) if it.get("item") else ""
            hsn = it.get("hsn_code") or item_doc_hsn or ""
            doc.append("items", {
                "item": it.get("item"),
                "item_name": it.get("item_name") or (frappe.db.get_value("Item", it.get("item"), "item_name") if it.get("item") else ""),
                "hsn_code": hsn,
                "stock_group": it.get("stock_group") or (frappe.db.get_value("Item", it.get("item"), "stock_group") if it.get("item") else "Sugar"),
                "quantity": flt(it.get("quantity")),
                "bags": flt(it.get("bags") or (flt(it.get("quantity")) * 2.0)),
                "rate": flt(it.get("rate")),
                "gst_rate": flt(it.get("gst_rate") if it.get("gst_rate") is not None else 5.0),
                "brokerage_method": it.get("brokerage_method") or "Percentage",
                "brokerage_rate": flt(it.get("brokerage_rate")),
                "percentage": flt(it.get("percentage") or (flt(it.get("brokerage_rate")) if (it.get("brokerage_method") or "Percentage") == "Percentage" else 0)),
                "per_bag": flt(it.get("per_bag") or (flt(it.get("brokerage_rate")) if it.get("brokerage_method") == "Per Bag" else 0)),
                "per_quintal": flt(it.get("per_quintal") or (flt(it.get("brokerage_rate")) if it.get("brokerage_method") == "Per Quintal" else 0)),
                "rate_source": it.get("rate_source") or "Direct Entry",
                "remarks": it.get("remarks")
            })
    else:
        doc.item = payload.get("item")
        doc.stock_group = payload.get("stock_group") or (frappe.db.get_value("Item", doc.item, "stock_group") if doc.item else "Sugar")
        doc.quantity = flt(payload.get("quantity"))
        doc.bags = flt(payload.get("bags") or doc.quantity * 2.0)
        doc.rate = flt(payload.get("rate"))

        # GST rate
        if payload.get("gst_rate") is not None and str(payload.get("gst_rate")).strip() != "":
            doc.gst_rate = flt(payload.get("gst_rate"))
        elif doc.stock_group:
            sg_gst = frappe.db.get_value("Stock Group", doc.stock_group, "default_gst_rate")
            doc.gst_rate = flt(sg_gst) if sg_gst is not None else 5.0
        else:
            doc.gst_rate = 5.0

        doc.brokerage_method = payload.get("brokerage_method") or "Percentage"
        doc.brokerage_rate = flt(payload.get("brokerage_rate"))
        doc.percentage = flt(payload.get("percentage") or (doc.brokerage_rate if doc.brokerage_method == "Percentage" else 0))
        doc.per_bag = flt(payload.get("per_bag") or (doc.brokerage_rate if doc.brokerage_method == "Per Bag" else 0))
        doc.per_quintal = flt(payload.get("per_quintal") or (doc.brokerage_rate if doc.brokerage_method == "Per Quintal" else 0))
        doc.rate_source = payload.get("rate_source") or "Direct Entry"

    doc.flags.ignore_permissions = True
    doc.flags.ignore_links = True
    doc.insert()
    if payload.get("submit", True):
        doc.submit()
    frappe.db.commit()
    return doc.as_dict()


@frappe.whitelist(methods=["POST"], allow_guest=True)
def save_sales_entry(data=None):
    """
    Submits a new Broker Sales Entry with computed brokerage and GST.
    Supports both single-item and multi-item voucher payloads.
    """
    if isinstance(data, str):
        payload = json.loads(data)
    else:
        payload = data or frappe.form_dict

    doc = frappe.new_doc("Broker Sales Entry")
    doc.posting_date = payload.get("posting_date") or nowdate()
    comp = payload.get("company") or frappe.defaults.get_user_default("company")
    if not comp and frappe.db.exists("DocType", "Company"):
        comps = frappe.get_all("Company", pluck="name")
        comp = comps[0] if comps else None
    doc.company = comp or "Default Company"
    doc.broker = payload.get("broker")
    b_name = payload.get("broker_name") or frappe.db.get_value("Brokers", doc.broker, "broker_name")
    if not b_name and frappe.db.exists("DocType", "Broker"):
        b_name = frappe.db.get_value("Broker", doc.broker, "broker_name")
    doc.broker_name = b_name or doc.broker
    doc.remarks = payload.get("remarks")

    c_name = payload.get("customer_name") or payload.get("party_name") or payload.get("customer")
    if c_name:
        if frappe.db.has_column("Broker Sales Entry", "customer_name"):
            doc.customer_name = c_name
        if frappe.db.has_column("Broker Sales Entry", "customer"):
            doc.customer = payload.get("customer") or c_name
    if payload.get("ref_no"):
        ref = payload.get("ref_no")
        doc.remarks = f"Ref: {ref} | {doc.remarks}" if doc.remarks else f"Ref: {ref}"

    items_list = payload.get("items")
    if items_list and isinstance(items_list, list) and len(items_list) > 0:
        first = items_list[0]
        doc.item = first.get("item")
        all_item_names = [it.get("item_name") or (frappe.db.get_value("Item", it.get("item"), "item_name") if it.get("item") else "") or it.get("item") for it in items_list if it.get("item")]
        doc.item_name = ", ".join(dict.fromkeys(filter(None, all_item_names))) or (first.get("item_name") or doc.item)
        all_groups = [it.get("stock_group") or (frappe.db.get_value("Item", it.get("item"), "stock_group") if it.get("item") else "") for it in items_list if it.get("item")]
        doc.stock_group = ", ".join(dict.fromkeys(filter(None, all_groups))) or "Sugar"
        doc.quantity = flt(sum(flt(it.get("quantity")) for it in items_list))
        doc.bags = flt(sum(flt(it.get("bags") or (flt(it.get("quantity")) * 2.0)) for it in items_list))
        doc.rate = flt(first.get("rate"))
        doc.brokerage_method = first.get("brokerage_method") or "Percentage"
        doc.brokerage_rate = flt(first.get("brokerage_rate"))

        for it in items_list:
            item_doc_hsn = get_item_hsn(it.get("item")) if it.get("item") else ""
            hsn = it.get("hsn_code") or item_doc_hsn or ""
            doc.append("items", {
                "item": it.get("item"),
                "item_name": it.get("item_name") or (frappe.db.get_value("Item", it.get("item"), "item_name") if it.get("item") else ""),
                "hsn_code": hsn,
                "stock_group": it.get("stock_group") or (frappe.db.get_value("Item", it.get("item"), "stock_group") if it.get("item") else "Sugar"),
                "quantity": flt(it.get("quantity")),
                "bags": flt(it.get("bags") or (flt(it.get("quantity")) * 2.0)),
                "rate": flt(it.get("rate")),
                "gst_rate": flt(it.get("gst_rate") if it.get("gst_rate") is not None else 5.0),
                "brokerage_method": it.get("brokerage_method") or "Percentage",
                "brokerage_rate": flt(it.get("brokerage_rate")),
                "percentage": flt(it.get("percentage") or (flt(it.get("brokerage_rate")) if (it.get("brokerage_method") or "Percentage") == "Percentage" else 0)),
                "per_bag": flt(it.get("per_bag") or (flt(it.get("brokerage_rate")) if it.get("brokerage_method") == "Per Bag" else 0)),
                "per_quintal": flt(it.get("per_quintal") or (flt(it.get("brokerage_rate")) if it.get("brokerage_method") == "Per Quintal" else 0)),
                "rate_source": it.get("rate_source") or "Direct Entry",
                "remarks": it.get("remarks")
            })
    else:
        doc.item = payload.get("item")
        doc.stock_group = payload.get("stock_group") or (frappe.db.get_value("Item", doc.item, "stock_group") if doc.item else "Sugar")
        doc.quantity = flt(payload.get("quantity"))
        doc.bags = flt(payload.get("bags") or doc.quantity * 2.0)
        doc.rate = flt(payload.get("rate"))

        # GST rate
        if payload.get("gst_rate") is not None and str(payload.get("gst_rate")).strip() != "":
            doc.gst_rate = flt(payload.get("gst_rate"))
        elif doc.stock_group:
            sg_gst = frappe.db.get_value("Stock Group", doc.stock_group, "default_gst_rate")
            doc.gst_rate = flt(sg_gst) if sg_gst is not None else 5.0
        else:
            doc.gst_rate = 5.0

        doc.brokerage_method = payload.get("brokerage_method") or "Percentage"
        doc.brokerage_rate = flt(payload.get("brokerage_rate"))
        doc.percentage = flt(payload.get("percentage") or (doc.brokerage_rate if doc.brokerage_method == "Percentage" else 0))
        doc.per_bag = flt(payload.get("per_bag") or (doc.brokerage_rate if doc.brokerage_method == "Per Bag" else 0))
        doc.per_quintal = flt(payload.get("per_quintal") or (doc.brokerage_rate if doc.brokerage_method == "Per Quintal" else 0))
        doc.rate_source = payload.get("rate_source") or "Direct Entry"

    doc.flags.ignore_permissions = True
    doc.flags.ignore_links = True
    doc.insert()
    if payload.get("submit", True):
        doc.submit()
    frappe.db.commit()
    return doc.as_dict()


@frappe.whitelist(methods=["GET", "POST"], allow_guest=True)
def get_entries(entry_type="Purchase", from_date=None, to_date=None, broker=None, limit=100):
    """
    Returns registered entries with totals including GST and Grand Total.
    """
    entry_type = (entry_type or "Purchase").strip().capitalize()
    doctype = "Broker Purchase Entry" if entry_type == "Purchase" else "Broker Sales Entry"

    filters = {}
    if from_date and to_date:
        filters["posting_date"] = ["between", [from_date, to_date]]
    elif from_date:
        filters["posting_date"] = [">=", from_date]
    elif to_date:
        filters["posting_date"] = ["<=", to_date]

    if broker:
        filters["broker"] = broker

    fields = [
        "name", "posting_date", "broker", "broker_name", "remarks",
        "item", "item_name", "stock_group", "quantity", "bags", "rate", "trade_amount",
        "gst_rate", "cgst_rate", "cgst_amount", "sgst_rate", "sgst_amount", "total_gst_amount", "grand_total",
        "brokerage_method", "brokerage_rate", "brokerage_amount", "status", "rate_source"
    ]
    for sf in ["settlement_status", "settled_amount", "outstanding_amount", "settled_brokerage", "outstanding_brokerage", "settlement_date"]:
        if frappe.db.has_column(doctype, sf):
            fields.append(sf)

    if entry_type == "Purchase":
        if frappe.db.has_column(doctype, "supplier"):
            fields.append("supplier")
        if frappe.db.has_column(doctype, "supplier_name"):
            fields.append("supplier_name")
    else:
        if frappe.db.has_column(doctype, "customer"):
            fields.append("customer")
        if frappe.db.has_column(doctype, "customer_name"):
            fields.append("customer_name")

    records = frappe.get_all(
        doctype,
        filters=filters,
        fields=fields,
        order_by="posting_date desc, creation desc",
        limit=int(limit or 200),
    )

    # Multi-entry counts and sums across payment and receipt entries
    v_names = [r.name for r in records]
    entry_counts = {}
    if v_names:
        tables_exist = []
        if frappe.db.table_exists("Broker Payment Entry"):
            tables_exist.append("SELECT voucher_no, amount FROM `tabBroker Payment Entry` WHERE voucher_no IN %(v_names)s AND docstatus = 1")
        if frappe.db.table_exists("Broker Receipt Entry"):
            tables_exist.append("SELECT voucher_no, amount FROM `tabBroker Receipt Entry` WHERE voucher_no IN %(v_names)s AND docstatus = 1")
        if tables_exist:
            union_query = " UNION ALL ".join(tables_exist)
            sql_cnt = f"SELECT voucher_no, COUNT(*) as cnt, COALESCE(SUM(amount), 0) as paid_sum FROM ({union_query}) t GROUP BY voucher_no"
            c_res = frappe.db.sql(sql_cnt, {"v_names": v_names}, as_dict=True)
            for x in c_res:
                entry_counts[x.voucher_no] = {"count": x.cnt, "paid": flt(x.paid_sum)}

    # Attach child items if present
    has_voucher_item_dt = frappe.db.exists("DocType", "Broker Voucher Item")
    has_item_hsn_col = has_voucher_item_dt and frappe.db.has_column("Broker Voucher Item", "hsn_code")

    for r in records:
        if entry_type == "Purchase":
            r["party_name"] = r.get("supplier_name") or r.get("supplier") or r.get("broker_name") or r.get("broker") or "Direct Party"
        else:
            r["party_name"] = r.get("customer_name") or r.get("customer") or r.get("broker_name") or r.get("broker") or "Direct Party"

        rem = str(r.get("remarks") or "").strip()
        if rem.lower().startswith("ref:"):
            parts = rem.split("|", 1)
            r["ref_no"] = parts[0].replace("Ref:", "").replace("ref:", "").strip()
            r["clean_remarks"] = parts[1].strip() if len(parts) > 1 else ""
        else:
            r["ref_no"] = ""
            r["clean_remarks"] = rem

        child_rows = []
        if has_voucher_item_dt:
            v_fields = [
                "item", "item_name", "stock_group", "quantity", "bags", "rate",
                "trade_amount", "gst_rate", "cgst_amount", "sgst_amount", "total_gst_amount",
                "grand_total", "brokerage_method", "brokerage_rate", "brokerage_amount", "rate_source"
            ]
            if has_item_hsn_col:
                v_fields.append("hsn_code")
            child_rows = frappe.get_all(
                "Broker Voucher Item",
                filters={"parent": r.name, "parenttype": doctype},
                fields=v_fields,
                order_by="idx asc"
            )

        if not child_rows and r.item:
            child_rows = [{
                "item": r.get("item"),
                "item_name": r.get("item_name") or r.get("item"),
                "stock_group": r.get("stock_group") or "Sugar",
                "hsn_code": get_item_hsn(r.get("item")),
                "quantity": flt(r.get("quantity")),
                "bags": flt(r.get("bags")),
                "rate": flt(r.get("rate")),
                "trade_amount": flt(r.get("trade_amount")),
                "gst_rate": flt(r.get("gst_rate") if r.get("gst_rate") is not None else 5.0),
                "cgst_amount": flt(r.get("cgst_amount") or 0),
                "sgst_amount": flt(r.get("sgst_amount") or 0),
                "total_gst_amount": flt(r.get("total_gst_amount") or 0),
                "grand_total": flt(r.get("grand_total") or r.get("trade_amount") or 0),
                "brokerage_method": r.get("brokerage_method") or "Percentage",
                "brokerage_rate": flt(r.get("brokerage_rate")),
                "brokerage_amount": flt(r.get("brokerage_amount")),
                "rate_source": r.get("rate_source") or "Direct Entry",
                "remarks": r.get("clean_remarks") or ""
            }]

        r["items"] = child_rows
        r["items_count"] = len(child_rows)
        if child_rows:
            r["stock_groups_list"] = list(dict.fromkeys(c.get("stock_group") for c in child_rows if c.get("stock_group")))
        else:
            r["stock_groups_list"] = [r.get("stock_group")] if r.get("stock_group") else []

        tot = flt(r.get("grand_total") or r.get("trade_amount") or 0)
        e_info = entry_counts.get(r.name, {"count": 0, "paid": 0.0})
        paid = max(flt(r.get("settled_amount") or 0), e_info["paid"])
        bal = max(0.0, round(tot - paid, 2))
        r["total_amount"] = tot
        r["paid_amount"] = paid
        r["balance_amount"] = bal
        r["payment_entries_count"] = e_info["count"]
        if bal <= 0 and tot > 0:
            r["settlement_status"] = "Settled"
        elif paid > 0:
            r["settlement_status"] = "Partially Settled"
        else:
            r["settlement_status"] = r.get("settlement_status") or "Pending"

    total_trade = sum(flt(r.trade_amount) for r in records)
    total_brokerage = sum(flt(r.brokerage_amount) for r in records)
    total_qty = sum(flt(r.quantity) for r in records)
    total_bags = sum(flt(r.get("bags") or 0) for r in records)
    total_gst = sum(flt(r.get("total_gst_amount") or 0) for r in records)
    total_grand = sum(flt(r.get("grand_total") or r.get("trade_amount") or 0) for r in records)
    total_settled = sum(flt(r.get("paid_amount") or 0) for r in records)
    total_outstanding = sum(flt(r.get("balance_amount") or 0) for r in records)

    return {
        "records": records,
        "total_count": len(records),
        "total_trade": round(total_trade, 2),
        "total_brokerage": round(total_brokerage, 2),
        "total_qty": round(total_qty, 2),
        "total_bags": round(total_bags, 2),
        "total_gst": round(total_gst, 2),
        "total_grand": round(total_grand, 2),
        "total_settled": round(total_settled, 2),
        "total_outstanding": round(total_outstanding, 2),
    }


@frappe.whitelist(methods=["GET", "POST"], allow_guest=True)
def get_item_wise_register(from_date=None, to_date=None, broker=None, item=None, stock_group=None):
    """
    Returns item-wise aggregated trading and brokerage register.
    Consolidates both purchase and sales vouchers per commodity/item.
    """
    filters_p = {}
    filters_s = {}
    if from_date and to_date:
        filters_p["posting_date"] = ["between", [from_date, to_date]]
        filters_s["posting_date"] = ["between", [from_date, to_date]]
    elif from_date:
        filters_p["posting_date"] = [">=", from_date]
        filters_s["posting_date"] = [">=", from_date]
    elif to_date:
        filters_p["posting_date"] = ["<=", to_date]
        filters_s["posting_date"] = ["<=", to_date]

    if broker:
        filters_p["broker"] = broker
        filters_s["broker"] = broker

    has_voucher_item_dt = frappe.db.exists("DocType", "Broker Voucher Item")

    # Fetch all purchase entries
    p_entries = frappe.get_all(
        "Broker Purchase Entry",
        filters=filters_p,
        fields=[
            "name", "posting_date", "broker", "broker_name", "item", "item_name", "stock_group",
            "quantity", "bags", "rate", "trade_amount", "brokerage_amount", "grand_total", "status"
        ],
        order_by="posting_date desc, creation desc"
    )

    # Fetch all sales entries
    s_entries = frappe.get_all(
        "Broker Sales Entry",
        filters=filters_s,
        fields=[
            "name", "posting_date", "broker", "broker_name", "item", "item_name", "stock_group",
            "quantity", "bags", "rate", "trade_amount", "brokerage_amount", "grand_total", "status"
        ],
        order_by="posting_date desc, creation desc"
    )

    items_map = {}

    def process_entry(entry, voucher_type):
        child_rows = []
        if has_voucher_item_dt:
            child_rows = frappe.get_all(
                "Broker Voucher Item",
                filters={"parent": entry.name, "parenttype": "Broker Purchase Entry" if voucher_type == "Purchase" else "Broker Sales Entry"},
                fields=[
                    "item", "item_name", "hsn_code", "stock_group", "quantity", "bags", "rate",
                    "trade_amount", "brokerage_method", "brokerage_rate", "brokerage_amount", "grand_total"
                ]
            )

        if not child_rows and entry.item:
            child_rows = [{
                "item": entry.item,
                "item_name": entry.item_name or entry.item,
                "hsn_code": get_item_hsn(entry.item),
                "stock_group": entry.stock_group or "Sugar",
                "quantity": flt(entry.quantity),
                "bags": flt(entry.bags),
                "rate": flt(entry.rate),
                "trade_amount": flt(entry.trade_amount),
                "brokerage_method": "Direct",
                "brokerage_rate": 0,
                "brokerage_amount": flt(entry.brokerage_amount),
                "grand_total": flt(entry.grand_total or entry.trade_amount)
            }]

        for row in child_rows:
            i_code = row.get("item")
            if not i_code:
                continue

            # Item and Stock group filters
            if item and i_code != item:
                continue
            i_sg = row.get("stock_group") or "Sugar"
            if stock_group and i_sg != stock_group:
                continue

            i_name = row.get("item_name") or i_code
            i_hsn = row.get("hsn_code") or get_item_hsn(i_code)
            if i_code not in items_map:
                items_map[i_code] = {
                    "item_code": i_code,
                    "item_name": i_name,
                    "hsn_code": i_hsn,
                    "stock_group": i_sg,
                    "purchase_qty": 0.0,
                    "purchase_bags": 0.0,
                    "purchase_trade": 0.0,
                    "purchase_brokerage": 0.0,
                    "sales_qty": 0.0,
                    "sales_bags": 0.0,
                    "sales_trade": 0.0,
                    "sales_brokerage": 0.0,
                    "total_trade": 0.0,
                    "total_brokerage": 0.0,
                    "vouchers_count": 0,
                    "vouchers": []
                }

            rec = items_map[i_code]
            qty = flt(row.get("quantity"))
            bags = flt(row.get("bags"))
            trade = flt(row.get("trade_amount"))
            brk = flt(row.get("brokerage_amount"))

            if voucher_type == "Purchase":
                rec["purchase_qty"] += qty
                rec["purchase_bags"] += bags
                rec["purchase_trade"] += trade
                rec["purchase_brokerage"] += brk
            else:
                rec["sales_qty"] += qty
                rec["sales_bags"] += bags
                rec["sales_trade"] += trade
                rec["sales_brokerage"] += brk

            rec["total_trade"] += trade
            rec["total_brokerage"] += brk
            rec["vouchers_count"] += 1
            rec["vouchers"].append({
                "voucher": entry.name,
                "posting_date": str(entry.posting_date),
                "voucher_type": voucher_type,
                "broker": entry.broker,
                "broker_name": entry.broker_name,
                "hsn_code": i_hsn,
                "quantity": qty,
                "bags": bags,
                "rate": flt(row.get("rate")),
                "trade_amount": trade,
                "brokerage_amount": brk,
                "grand_total": flt(row.get("grand_total") or trade),
                "status": entry.status
            })

    for p in p_entries:
        process_entry(p, "Purchase")
    for s in s_entries:
        process_entry(s, "Sell")

    # Round all values
    item_list = list(items_map.values())
    for itm in item_list:
        itm["purchase_qty"] = round(itm["purchase_qty"], 2)
        itm["purchase_bags"] = round(itm["purchase_bags"], 2)
        itm["purchase_trade"] = round(itm["purchase_trade"], 2)
        itm["purchase_brokerage"] = round(itm["purchase_brokerage"], 2)
        itm["sales_qty"] = round(itm["sales_qty"], 2)
        itm["sales_bags"] = round(itm["sales_bags"], 2)
        itm["sales_trade"] = round(itm["sales_trade"], 2)
        itm["sales_brokerage"] = round(itm["sales_brokerage"], 2)
        itm["total_trade"] = round(itm["total_trade"], 2)
        itm["total_brokerage"] = round(itm["total_brokerage"], 2)
        itm["net_qty"] = round(itm["purchase_qty"] - itm["sales_qty"], 2)

    item_list.sort(key=lambda x: x["total_trade"], reverse=True)

    summary = {
        "total_items": len(item_list),
        "total_purchase_qty": round(sum(i["purchase_qty"] for i in item_list), 2),
        "total_purchase_trade": round(sum(i["purchase_trade"] for i in item_list), 2),
        "total_purchase_brokerage": round(sum(i["purchase_brokerage"] for i in item_list), 2),
        "total_sales_qty": round(sum(i["sales_qty"] for i in item_list), 2),
        "total_sales_trade": round(sum(i["sales_trade"] for i in item_list), 2),
        "total_sales_brokerage": round(sum(i["sales_brokerage"] for i in item_list), 2),
        "overall_trade": round(sum(i["total_trade"] for i in item_list), 2),
        "overall_brokerage": round(sum(i["total_brokerage"] for i in item_list), 2),
        "total_vouchers": sum(i["vouchers_count"] for i in item_list)
    }

    return {
        "items": item_list,
        "summary": summary
    }


@frappe.whitelist(methods=["GET", "POST"], allow_guest=True)
def get_dashboard_summary():
    """
    Returns summary statistics for the Brokerage Desk.
    """
    broker_dt = "Brokers" if frappe.db.exists("DocType", "Brokers") else "Broker"
    total_brokers = frappe.db.count(broker_dt, {"status": "Active"})
    purchase_brokers = frappe.db.count(broker_dt, {"status": "Active", "applicable_for_purchase": 1})
    sales_brokers = frappe.db.count(broker_dt, {"status": "Active", "applicable_for_sales": 1})

    p_stats = frappe.db.sql("""
        SELECT COUNT(*), COALESCE(SUM(trade_amount), 0), COALESCE(SUM(brokerage_amount), 0)
        FROM `tabBroker Purchase Entry`
        WHERE docstatus = 1
    """)[0]

    s_stats = frappe.db.sql("""
        SELECT COUNT(*), COALESCE(SUM(trade_amount), 0), COALESCE(SUM(brokerage_amount), 0)
        FROM `tabBroker Sales Entry`
        WHERE docstatus = 1
    """)[0]

    return {
        "brokers": {
            "total": total_brokers,
            "purchase": purchase_brokers,
            "sales": sales_brokers,
        },
        "purchase": {
            "count": p_stats[0],
            "total_trade": round(flt(p_stats[1]), 2),
            "total_brokerage": round(flt(p_stats[2]), 2),
        },
        "sales": {
            "count": s_stats[0],
            "total_trade": round(flt(s_stats[1]), 2),
            "total_brokerage": round(flt(s_stats[2]), 2),
        },
    }


@frappe.whitelist(methods=["POST", "GET"], allow_guest=True)
def sync_legacy_brokers():
    """
    Copies any legacy Broker records from sugar_module's Broker into brokerage_module's dedicated Brokers doctype.
    """
    synced = 0
    if not frappe.db.exists("DocType", "Broker"):
        return {"synced": 0, "total": frappe.db.count("Brokers")}

    brokers = frappe.get_all("Broker", fields=["*"])
    for b in brokers:
        if not frappe.db.exists("Brokers", b.name):
            new_b = frappe.new_doc("Brokers")
            new_b.name = b.name
            new_b.broker_name = b.broker_name
            new_b.mobile_no = b.mobile_no or ""
            new_b.email = b.email or ""
            new_b.address = b.address or ""
            new_b.city = b.city or ""
            new_b.state = b.state or ""
            new_b.gst_number = b.gst_number or ""
            new_b.status = b.status or "Active"
            new_b.applicable_for_purchase = b.applicable_for_purchase
            new_b.applicable_for_sales = b.applicable_for_sales

            # purchase rules
            p_rules = frappe.get_all(
                "Broker Rate Item",
                filters={"parent": b.name, "parenttype": "Broker", "parentfield": "purchase_brokerage_rules"},
                fields=["*"],
            )
            for r in p_rules:
                new_b.append("purchase_brokerage_rules", {
                    "item": r.item,
                    "item_name": r.item_name,
                    "brokerage_method": r.brokerage_method,
                    "percentage": r.percentage,
                    "per_bag": r.per_bag,
                    "per_quintal": r.per_quintal,
                    "remarks": r.remarks,
                })

            # sales rules
            s_rules = frappe.get_all(
                "Broker Rate Item",
                filters={"parent": b.name, "parenttype": "Broker", "parentfield": "sales_brokerage_rules"},
                fields=["*"],
            )
            for r in s_rules:
                new_b.append("sales_brokerage_rules", {
                    "item": r.item,
                    "item_name": r.item_name,
                    "brokerage_method": r.brokerage_method,
                    "percentage": r.percentage,
                    "per_bag": r.per_bag,
                    "per_quintal": r.per_quintal,
                    "remarks": r.remarks,
                })

            new_b.flags.ignore_permissions = True
            new_b.flags.ignore_mandatory = True
            new_b.insert(set_name=b.name)
            synced += 1

    frappe.db.commit()
    return {"synced": synced, "total_brokers": frappe.db.count("Brokers")}


@frappe.whitelist(methods=["GET", "POST"], allow_guest=True)
def get_sales_outstanding_register(from_date=None, to_date=None, broker=None, settlement_status=None, query=None, limit=200):
    """
    Returns Sales Outstandings Register:
    - Detailed voucher records with trade amount, brokerage, settled amount, outstanding trade, outstanding brokerage, days ageing.
    - Grouped broker summary with total trade dues and brokerage dues.
    - Summary KPI statistics and ageing buckets (0-7, 8-15, 16-30, 30+ days).
    """
    filters = {"docstatus": 1}

    if from_date and to_date:
        filters["posting_date"] = ["between", [from_date, to_date]]
    elif from_date:
        filters["posting_date"] = [">=", from_date]
    elif to_date:
        filters["posting_date"] = ["<=", to_date]

    if broker:
        filters["broker"] = broker

    if settlement_status and settlement_status != "All":
        filters["settlement_status"] = settlement_status

    fields = [
        "name", "posting_date", "broker", "broker_name",
        "item", "item_name", "stock_group", "quantity", "bags", "rate", "trade_amount",
        "gst_rate", "cgst_rate", "cgst_amount", "sgst_rate", "sgst_amount", "total_gst_amount", "grand_total",
        "brokerage_method", "brokerage_rate", "brokerage_amount",
        "settled_amount", "outstanding_amount", "settled_brokerage", "outstanding_brokerage",
        "settlement_status", "settlement_date", "status", "rate_source", "remarks"
    ]

    records = frappe.get_all(
        "Broker Sales Entry",
        filters=filters,
        fields=fields,
        order_by="posting_date desc, creation desc",
        limit=int(limit or 200),
    )

    today = getdate(nowdate())
    ageing_buckets = {
        "0-7 Days": {"count": 0, "trade_amount": 0.0, "brokerage": 0.0},
        "8-15 Days": {"count": 0, "trade_amount": 0.0, "brokerage": 0.0},
        "16-30 Days": {"count": 0, "trade_amount": 0.0, "brokerage": 0.0},
        "30+ Days": {"count": 0, "trade_amount": 0.0, "brokerage": 0.0},
    }

    broker_map = {}

    for r in records:
        trade_amt = flt(r.trade_amount)
        brk_amt = flt(r.brokerage_amount)
        settled_amt = flt(r.settled_amount)
        settled_brk = flt(r.settled_brokerage)

        out_trade = max(0.0, round(trade_amt - settled_amt, 2))
        out_brk = max(0.0, round(brk_amt - settled_brk, 2))

        r["trade_amount"] = trade_amt
        r["brokerage_amount"] = brk_amt
        r["settled_amount"] = settled_amt
        r["settled_brokerage"] = settled_brk
        r["outstanding_amount"] = out_trade
        r["outstanding_brokerage"] = out_brk

        p_date = getdate(r.posting_date) if r.posting_date else today
        days = (today - p_date).days
        r["days_outstanding"] = max(0, days)

        if days <= 7:
            bucket = "0-7 Days"
        elif days <= 15:
            bucket = "8-15 Days"
        elif days <= 30:
            bucket = "16-30 Days"
        else:
            bucket = "30+ Days"

        r["ageing_bucket"] = bucket

        # Tally ageing bucket
        ageing_buckets[bucket]["count"] += 1
        ageing_buckets[bucket]["trade_amount"] += out_trade
        ageing_buckets[bucket]["brokerage"] += out_brk

        # Group by broker
        b_key = r.broker or "Unknown"
        if b_key not in broker_map:
            broker_info = frappe.db.get_value("Brokers", b_key, ["mobile_no", "city"], as_dict=True) or {}
            broker_map[b_key] = {
                "broker": b_key,
                "broker_name": r.broker_name or b_key,
                "mobile_no": broker_info.get("mobile_no") or "",
                "city": broker_info.get("city") or "",
                "vouchers_count": 0,
                "pending_vouchers_count": 0,
                "total_quantity": 0.0,
                "total_bags": 0.0,
                "total_trade_amount": 0.0,
                "total_trade_outstanding": 0.0,
                "total_brokerage": 0.0,
                "total_brokerage_outstanding": 0.0,
                "settled_brokerage": 0.0,
                "status": "Settled",
                "vouchers": []
            }

        bm = broker_map[b_key]
        bm["vouchers_count"] += 1
        if r.settlement_status != "Settled":
            bm["pending_vouchers_count"] += 1
        bm["total_quantity"] += flt(r.quantity)
        bm["total_bags"] += flt(r.bags)
        bm["total_trade_amount"] += trade_amt
        bm["total_trade_outstanding"] += out_trade
        bm["total_brokerage"] += brk_amt
        bm["total_brokerage_outstanding"] += out_brk
        bm["settled_brokerage"] += settled_brk
        bm["vouchers"].append(r)

    # Format broker map
    broker_summary = []
    for bm in broker_map.values():
        bm["total_quantity"] = round(bm["total_quantity"], 2)
        bm["total_bags"] = round(bm["total_bags"], 2)
        bm["total_trade_amount"] = round(bm["total_trade_amount"], 2)
        bm["total_trade_outstanding"] = round(bm["total_trade_outstanding"], 2)
        bm["total_brokerage"] = round(bm["total_brokerage"], 2)
        bm["total_brokerage_outstanding"] = round(bm["total_brokerage_outstanding"], 2)
        bm["settled_brokerage"] = round(bm["settled_brokerage"], 2)

        if bm["total_brokerage_outstanding"] <= 0 and bm["total_trade_outstanding"] <= 0:
            bm["status"] = "Settled"
        elif bm["total_brokerage_outstanding"] >= 10000 or bm["total_trade_outstanding"] >= 500000:
            bm["status"] = "High Due"
        else:
            bm["status"] = "Due"
        broker_summary.append(bm)

    broker_summary.sort(key=lambda x: (x["total_brokerage_outstanding"], x["total_trade_outstanding"]), reverse=True)

    # Text Query Filter if provided
    if query:
        q = query.lower()
        records = [
            r for r in records
            if q in r["name"].lower()
            or q in (r.get("broker_name") or "").lower()
            or q in (r.get("broker") or "").lower()
            or q in (r.get("item_name") or "").lower()
        ]
        broker_summary = [
            b for b in broker_summary
            if q in b["broker_name"].lower()
            or q in b["broker"].lower()
            or q in b["city"].lower()
        ]

    total_trade = sum(r["trade_amount"] for r in records)
    total_trade_out = sum(r["outstanding_amount"] for r in records)
    total_brk = sum(r["brokerage_amount"] for r in records)
    total_brk_out = sum(r["outstanding_brokerage"] for r in records)
    total_brk_settled = sum(r["settled_brokerage"] for r in records)
    total_qty = sum(flt(r.quantity) for r in records)
    total_bags = sum(flt(r.bags) for r in records)

    pending_count = sum(1 for r in records if r["settlement_status"] != "Settled")
    settled_count = sum(1 for r in records if r["settlement_status"] == "Settled")
    brokers_with_dues = sum(1 for b in broker_summary if b["total_brokerage_outstanding"] > 0 or b["total_trade_outstanding"] > 0)

    for k in ageing_buckets:
        ageing_buckets[k]["trade_amount"] = round(ageing_buckets[k]["trade_amount"], 2)
        ageing_buckets[k]["brokerage"] = round(ageing_buckets[k]["brokerage"], 2)

    return {
        "records": records,
        "broker_summary": broker_summary,
        "brackets": ageing_buckets,
        "summary": {
            "total_vouchers": len(records),
            "pending_vouchers": pending_count,
            "settled_vouchers": settled_count,
            "total_trade_volume": round(total_trade, 2),
            "total_trade_outstanding": round(total_trade_out, 2),
            "total_brokerage": round(total_brk, 2),
            "total_brokerage_outstanding": round(total_brk_out, 2),
            "total_brokerage_settled": round(total_brk_settled, 2),
            "total_qty": round(total_qty, 2),
            "total_bags": round(total_bags, 2),
            "total_brokers": len(broker_summary),
            "brokers_with_dues": brokers_with_dues,
            "ageing_summary": ageing_buckets,
        }
    }


@frappe.whitelist(methods=["POST"], allow_guest=True)
def settle_sales_entry(voucher_id=None, settled_trade_amount=None, settled_brokerage=None, remarks=None, mark_full=False, **kwargs):
    """
    Records settlement against a Broker Sales Entry voucher.
    """
    voucher_id = voucher_id or frappe.form_dict.get("voucher_id") or kwargs.get("voucher_id")
    if not voucher_id or not frappe.db.exists("Broker Sales Entry", voucher_id):
        frappe.throw(_("Broker Sales Entry {0} not found.").format(voucher_id))

    doc = frappe.get_doc("Broker Sales Entry", voucher_id)
    raw_mark_full = mark_full if mark_full is not None else frappe.form_dict.get("mark_full")
    is_mark_full = raw_mark_full in (1, "1", True, "true")

    total_voucher_amt = flt(doc.grand_total if flt(doc.grand_total) > 0 else doc.trade_amount)

    if is_mark_full:
        doc.settled_amount = total_voucher_amt
        doc.settled_brokerage = doc.brokerage_amount
        doc.outstanding_amount = 0.0
        doc.outstanding_brokerage = 0.0
        doc.settlement_status = "Settled"
        doc.settlement_date = nowdate()
    else:
        if settled_trade_amount is not None:
            doc.settled_amount = flt(settled_trade_amount)
        if settled_brokerage is not None:
            doc.settled_brokerage = flt(settled_brokerage)

        doc.outstanding_amount = max(0.0, round(total_voucher_amt - flt(doc.settled_amount), 2))
        doc.outstanding_brokerage = max(0.0, round(flt(doc.brokerage_amount) - flt(doc.settled_brokerage), 2))

        if doc.outstanding_brokerage <= 0 and (doc.settled_brokerage > 0 or doc.settled_amount >= total_voucher_amt):
            doc.settlement_status = "Settled"
        elif doc.settled_brokerage > 0 or doc.settled_amount > 0:
            doc.settlement_status = "Partially Settled"
        else:
            doc.settlement_status = "Pending"

        doc.settlement_date = nowdate()

    if remarks:
        existing = (doc.remarks or "").strip()
        doc.remarks = f"{existing}\n[Settlement {nowdate()}]: {remarks}".strip()

    doc.db_set({
        "settled_amount": doc.settled_amount,
        "settled_brokerage": doc.settled_brokerage,
        "outstanding_amount": doc.outstanding_amount,
        "outstanding_brokerage": doc.outstanding_brokerage,
        "settlement_status": doc.settlement_status,
        "settlement_date": doc.settlement_date,
        "remarks": doc.remarks,
    })
    frappe.db.commit()

    return {
        "success": True,
        "name": doc.name,
        "settlement_status": doc.settlement_status,
        "settled_amount": doc.settled_amount,
        "outstanding_amount": doc.outstanding_amount,
        "settled_brokerage": doc.settled_brokerage,
        "outstanding_brokerage": doc.outstanding_brokerage,
    }


# ==============================================================================
# USD / INR EXCHANGE RATE CONVERTER & DAILY AUTO-SYNC
# ==============================================================================

def fetch_live_usd_inr_rate():
    """
    Fetches real-time USD to INR exchange rate.
    Primary: Frankfurter (Official European Central Bank daily exchange rates)
    Fallback: Open Exchange Rates (open.er-api.com)
    """
    import requests

    # 1. Primary: Frankfurter API
    try:
        res = requests.get(
            "https://api.frankfurter.app/latest?from=USD&to=INR",
            timeout=8,
            headers={"User-Agent": "ERPNext-BrokerageModule/1.0"}
        )
        if res.status_code == 200:
            data = res.json()
            rate = flt(data.get("rates", {}).get("INR"), 4)
            rate_date = data.get("date") or nowdate()
            if rate > 0:
                return {
                    "rate": rate,
                    "date": rate_date,
                    "source": "Frankfurter API / European Central Bank",
                    "status": "Active"
                }
    except Exception as e:
        frappe.log_error(f"Frankfurter API error: {e}", "Dollar Rate Fetch")

    # 2. Fallback: Open ER API
    try:
        res = requests.get(
            "https://open.er-api.com/v6/latest/USD",
            timeout=8,
            headers={"User-Agent": "ERPNext-BrokerageModule/1.0"}
        )
        if res.status_code == 200:
            data = res.json()
            rate = flt(data.get("rates", {}).get("INR"), 4)
            rate_date = (data.get("time_last_update_utc") or "")[:10] or nowdate()
            if rate > 0:
                return {
                    "rate": rate,
                    "date": rate_date,
                    "source": "Open Exchange Rates (open.er-api.com)",
                    "status": "Fallback"
                }
    except Exception as e:
        frappe.log_error(f"Open ER API error: {e}", "Dollar Rate Fetch")

    return None


def sync_erpnext_currency_exchange(rate, rate_date):
    """
    Syncs the fetched USD to INR rate into ERPNext standard Currency Exchange doctype.
    """
    if not frappe.db.exists("DocType", "Currency Exchange"):
        return

    try:
        rate_date = rate_date or nowdate()
        existing = frappe.db.get_value(
            "Currency Exchange",
            {
                "date": rate_date,
                "from_currency": "USD",
                "to_currency": "INR",
                "for_buying": 1,
                "for_selling": 1,
            },
            "name"
        )
        if existing:
            frappe.db.set_value("Currency Exchange", existing, "exchange_rate", flt(rate, 4))
        else:
            doc = frappe.get_doc({
                "doctype": "Currency Exchange",
                "date": rate_date,
                "from_currency": "USD",
                "to_currency": "INR",
                "exchange_rate": flt(rate, 4),
                "for_buying": 1,
                "for_selling": 1,
            })
            doc.insert(ignore_permissions=True)
    except Exception as e:
        frappe.log_error(f"sync_erpnext_currency_exchange error: {e}", "Dollar Rate Sync")


def update_daily_usd_rate(force=False):
    """
    Scheduled daily task and manual update routine.
    Fetches latest USD/INR rate and updates Dollar Rate Settings and Currency Exchange.
    """
    try:
        if not frappe.db.exists("DocType", "Dollar Rate Settings"):
            return None

        settings = frappe.get_single("Dollar Rate Settings")

        # If manual override is enabled and not a force refresh, skip external update
        if not force and getattr(settings, "manual_override", 0):
            return {
                "rate": flt(settings.usd_to_inr_rate, 4),
                "inr_to_usd": flt(settings.inr_to_usd_rate, 6),
                "date": str(settings.last_sync_date or nowdate()),
                "last_updated": str(settings.last_sync_datetime or ""),
                "source": settings.api_source or "Manual Override",
                "status": "Manual Override",
            }

        fetch_result = fetch_live_usd_inr_rate()
        if fetch_result and fetch_result.get("rate"):
            rate = fetch_result["rate"]
            rate_date = fetch_result.get("date") or nowdate()
            source = fetch_result.get("source")
            status = fetch_result.get("status", "Active")

            settings.usd_to_inr_rate = flt(rate, 4)
            settings.inr_to_usd_rate = round(1.0 / flt(rate), 6)
            settings.last_sync_datetime = now()
            settings.last_sync_date = rate_date
            settings.api_source = source
            settings.status = status
            settings.save(ignore_permissions=True)

            sync_erpnext_currency_exchange(rate, rate_date)
            frappe.db.commit()

            return {
                "rate": settings.usd_to_inr_rate,
                "inr_to_usd": settings.inr_to_usd_rate,
                "date": str(settings.last_sync_date),
                "last_updated": str(settings.last_sync_datetime),
                "source": settings.api_source,
                "status": settings.status,
                "updated": True,
            }
        else:
            settings.status = "Fallback"
            settings.save(ignore_permissions=True)
            frappe.db.commit()
    except Exception as e:
        frappe.log_error(f"update_daily_usd_rate error: {e}", "Dollar Rate Settings")

    return None


@frappe.whitelist(methods=["GET", "POST"], allow_guest=True)
def get_dollar_rate():
    """
    Returns current USD to INR exchange rate configuration.
    Auto-updates if last sync date is not today and auto_update_daily is enabled.
    """
    try:
        if not frappe.db.exists("DocType", "Dollar Rate Settings"):
            return {
                "rate": 94.95,
                "inr_to_usd": 0.010532,
                "date": nowdate(),
                "last_updated": now(),
                "source": "Default Fallback",
                "status": "Active",
            }

        settings = frappe.get_single("Dollar Rate Settings")

        today = nowdate()
        needs_daily_update = (
            getattr(settings, "auto_update_daily", 1)
            and not getattr(settings, "manual_override", 0)
            and (not settings.last_sync_date or str(settings.last_sync_date) != str(today))
        )

        if needs_daily_update:
            try:
                update_daily_usd_rate(force=False)
                settings = frappe.get_single("Dollar Rate Settings")
            except Exception:
                pass

        rate = flt(settings.usd_to_inr_rate or 94.95, 4)
        inr_to_usd = flt(settings.inr_to_usd_rate or (round(1.0 / rate, 6) if rate else 0.010532), 6)

        return {
            "rate": rate,
            "inr_to_usd": inr_to_usd,
            "date": str(settings.last_sync_date or today),
            "last_updated": str(settings.last_sync_datetime or ""),
            "auto_update_daily": getattr(settings, "auto_update_daily", 1),
            "manual_override": getattr(settings, "manual_override", 0),
            "source": settings.api_source or "Frankfurter API / European Central Bank",
            "status": settings.status or "Active",
        }
    except Exception as e:
        frappe.log_error(f"get_dollar_rate error: {e}", "Dollar Rate Settings")
        return {
            "rate": 94.95,
            "inr_to_usd": 0.010532,
            "date": nowdate(),
            "last_updated": now(),
            "source": "Default Fallback",
            "status": "Active",
        }


@frappe.whitelist(methods=["GET", "POST"], allow_guest=True)
def refresh_dollar_rate():
    """
    Manual trigger to force-fetch latest USD/INR exchange rate from live API.
    """
    res = update_daily_usd_rate(force=True)
    if not res:
        return get_dollar_rate()
    return res


# ==============================================================================
# PAYMENT & RECEIPT ENTRIES, MULTI-ENTRY TRACKING & REGISTERS
# ==============================================================================

@frappe.whitelist(methods=["GET", "POST"], allow_guest=True)
def get_payment_entry_bootstrap():
    """
    Returns bootstrap metadata for Payment and Receipt entry forms:
    - Default company
    - Today's date
    - Payment modes list
    - USD exchange rate
    """
    comp = frappe.defaults.get_user_default("company")
    if not comp and frappe.db.exists("DocType", "Company"):
        comps = frappe.get_all("Company", pluck="name")
        comp = comps[0] if comps else "Default Company"

    payment_modes = ["Bank Transfer", "Cheque", "Cash", "RTGS / NEFT", "UPI", "Demand Draft"]

    return {
        "company": comp or "Default Company",
        "posting_date": nowdate(),
        "payment_modes": payment_modes,
    }


@frappe.whitelist(methods=["GET", "POST"], allow_guest=True)
def get_vouchers_for_settlement(broker=None, voucher_type=None, search=None, pending_only=False, limit=100):
    """
    Returns vouchers matching broker and filters, with calculated total_amount,
    paid_amount, balance_amount, settlement_status, and multi-entries count.
    Supports both single broker queries and global desk searches.
    """
    results = []
    types_to_fetch = [voucher_type] if voucher_type else ["Broker Purchase Entry", "Broker Sales Entry"]

    for v_type in types_to_fetch:
        if not frappe.db.exists("DocType", v_type):
            continue
        filters = {"docstatus": 1}
        if broker:
            filters["broker"] = broker

        fields = [
            "name", "posting_date", "broker", "broker_name", "item", "item_name",
            "quantity", "bags", "rate", "trade_amount", "grand_total",
            "brokerage_amount", "status", "docstatus"
        ]
        if frappe.db.has_column(v_type, "settlement_status"):
            fields.extend(["settlement_status", "settled_amount", "outstanding_amount", "settlement_date"])

        records = frappe.get_all(
            v_type,
            filters=filters,
            fields=fields,
            order_by="posting_date desc, creation desc",
            limit=int(limit or 100)
        )

        v_names = [r.name for r in records]
        pmt_counts = {}
        if v_names and frappe.db.table_exists("Broker Payment Entry"):
            res = frappe.db.sql("""
                SELECT voucher_no, COUNT(*) as cnt, COALESCE(SUM(amount), 0) as paid_sum
                FROM `tabBroker Payment Entry`
                WHERE voucher_no IN %(v_names)s AND docstatus = 1
                GROUP BY voucher_no
            """, {"v_names": v_names}, as_dict=True)
            for x in res:
                pmt_counts[x.voucher_no] = {"count": x.cnt, "paid": flt(x.paid_sum)}

        rcp_counts = {}
        if v_names and frappe.db.table_exists("Broker Receipt Entry"):
            res = frappe.db.sql("""
                SELECT voucher_no, COUNT(*) as cnt, COALESCE(SUM(amount), 0) as paid_sum
                FROM `tabBroker Receipt Entry`
                WHERE voucher_no IN %(v_names)s AND docstatus = 1
                GROUP BY voucher_no
            """, {"v_names": v_names}, as_dict=True)
            for x in res:
                rcp_counts[x.voucher_no] = {"count": x.cnt, "paid": flt(x.paid_sum)}

        for r in records:
            tot = flt(r.grand_total if flt(r.grand_total) > 0 else r.trade_amount)
            pmt_info = pmt_counts.get(r.name, {"count": 0, "paid": 0.0})
            rcp_info = rcp_counts.get(r.name, {"count": 0, "paid": 0.0})
            entries_count = pmt_info["count"] + rcp_info["count"]
            calculated_paid = round(pmt_info["paid"] + rcp_info["paid"], 2)

            stored_settled = flt(r.get("settled_amount") or 0)
            paid = max(calculated_paid, stored_settled)
            bal = max(0.0, round(tot - paid, 2))

            if bal <= 0 and tot > 0:
                s_status = "Settled"
            elif paid > 0:
                s_status = "Partially Settled"
            else:
                s_status = r.get("settlement_status") or "Pending"

            raw_pending_only = pending_only if pending_only is not None else frappe.form_dict.get("pending_only")
            is_pending_only = raw_pending_only in (1, "1", True, "true")
            if is_pending_only and s_status == "Settled":
                continue

            if search:
                s_lower = search.lower()
                matches = (
                    s_lower in (r.name or "").lower() or
                    s_lower in (r.broker_name or "").lower() or
                    s_lower in (r.item_name or "").lower()
                )
                if not matches:
                    continue

            results.append({
                "voucher_type": v_type,
                "voucher_no": r.name,
                "name": r.name,
                "posting_date": str(r.posting_date),
                "broker": r.broker,
                "broker_name": r.broker_name or r.broker,
                "item_name": r.item_name or r.item,
                "quantity": flt(r.quantity),
                "bags": flt(r.bags),
                "rate": flt(r.rate),
                "trade_amount": flt(r.trade_amount),
                "grand_total": flt(r.grand_total),
                "total_amount": tot,
                "paid_amount": paid,
                "balance_amount": bal,
                "brokerage_amount": flt(r.brokerage_amount),
                "settlement_status": s_status,
                "entries_count": entries_count,
            })

    results.sort(key=lambda x: str(x["posting_date"]), reverse=True)
    return results


@frappe.whitelist(methods=["GET", "POST"], allow_guest=True)
def get_voucher_payment_details(voucher_type=None, voucher_no=None):
    """
    Returns full details of a voucher including:
    - total_amount
    - paid_amount
    - balance_amount
    - settlement_status
    - complete multi-entries history (all Payment and Receipt entries recorded against this voucher)
    """
    voucher_type = voucher_type or frappe.form_dict.get("voucher_type")
    voucher_no = voucher_no or frappe.form_dict.get("voucher_no")
    if not voucher_type and voucher_no:
        if voucher_no.startswith("BPE") or frappe.db.exists("Broker Purchase Entry", voucher_no):
            voucher_type = "Broker Purchase Entry"
        elif voucher_no.startswith("BSE") or frappe.db.exists("Broker Sales Entry", voucher_no):
            voucher_type = "Broker Sales Entry"

    if not voucher_type or not voucher_no or not frappe.db.exists(voucher_type, voucher_no):
        frappe.throw(_("Voucher {0} ({1}) not found.").format(voucher_no, voucher_type))

    v_doc = frappe.get_doc(voucher_type, voucher_no)
    tot = flt(v_doc.grand_total if flt(v_doc.grand_total) > 0 else v_doc.trade_amount)

    entries = []
    entry_fields = [
        "name as entry_id",
        "posting_date",
        "payment_mode",
        "reference_no",
        "reference_date",
        "amount",
        "total_paid_after",
        "balance_amount",
        "remarks",
        "status",
        "docstatus",
        "creation",
        "owner"
    ]
    if frappe.db.table_exists("Broker Payment Entry"):
        pmt_rows = frappe.get_all(
            "Broker Payment Entry",
            filters={"voucher_no": voucher_no},
            fields=entry_fields,
            order_by="posting_date asc, creation asc"
        )
        for r in pmt_rows:
            r["entry_type"] = "Payment"
        entries.extend(pmt_rows)

    if frappe.db.table_exists("Broker Receipt Entry"):
        rcp_rows = frappe.get_all(
            "Broker Receipt Entry",
            filters={"voucher_no": voucher_no},
            fields=entry_fields,
            order_by="posting_date asc, creation asc"
        )
        for r in rcp_rows:
            r["entry_type"] = "Receipt"
        entries.extend(rcp_rows)

    entries.sort(key=lambda x: (str(x.get("posting_date") or ""), str(x.get("creation") or "")))

    running_paid = 0.0
    for e in entries:
        if e.get("docstatus") == 1:
            running_paid += flt(e.get("amount") or 0)
        e["running_paid"] = round(running_paid, 2)
        e["running_balance"] = max(0.0, round(tot - running_paid, 2))
        e["posting_date"] = str(e.get("posting_date") or "")
        e["reference_date"] = str(e.get("reference_date") or "")

    paid_sum = running_paid
    if paid_sum == 0 and hasattr(v_doc, "settled_amount") and flt(v_doc.settled_amount) > 0:
        paid_sum = flt(v_doc.settled_amount)

    balance = max(0.0, round(tot - paid_sum, 2))
    if balance <= 0 and tot > 0:
        s_status = "Settled"
    elif paid_sum > 0:
        s_status = "Partially Settled"
    else:
        s_status = getattr(v_doc, "settlement_status", "Pending") or "Pending"

    progress_pct = round((paid_sum / tot) * 100.0, 2) if tot > 0 else 0.0
    financials = {
        "total_amount": tot,
        "paid_amount": paid_sum,
        "balance_amount": balance,
        "settlement_status": s_status,
        "progress_percent": progress_pct,
    }

    return {
        "voucher": {
            "name": v_doc.name,
            "voucher_type": voucher_type,
            "posting_date": str(v_doc.posting_date),
            "broker": v_doc.broker,
            "broker_name": v_doc.broker_name or v_doc.broker,
            "item": getattr(v_doc, "item", None),
            "item_name": getattr(v_doc, "item_name", None),
            "quantity": flt(getattr(v_doc, "quantity", 0)),
            "bags": flt(getattr(v_doc, "bags", 0)),
            "rate": flt(getattr(v_doc, "rate", 0)),
            "trade_amount": flt(getattr(v_doc, "trade_amount", 0)),
            "grand_total": flt(getattr(v_doc, "grand_total", 0)),
            "brokerage_amount": flt(getattr(v_doc, "brokerage_amount", 0)),
            "status": v_doc.status,
            "remarks": getattr(v_doc, "remarks", None),
        },
        "total_amount": tot,
        "paid_amount": paid_sum,
        "balance_amount": balance,
        "settlement_status": s_status,
        "progress_percent": progress_pct,
        "financials": financials,
        "entries": entries,
    }


@frappe.whitelist(methods=["GET", "POST"], allow_guest=True)
def get_full_voucher(voucher_no=None, voucher_type=None):
    """
    Returns full, rich details of any voucher (Purchase, Sales, Payment, Receipt)
    including item line items, taxes, brokerage, financial totals, and settlement ledger.
    """
    voucher_no = (voucher_no or frappe.form_dict.get("voucher_no") or "").strip()
    voucher_type = (voucher_type or frappe.form_dict.get("voucher_type") or "").strip()

    if not voucher_no:
        frappe.throw(_("Voucher number is required."))

    # Auto-detect voucher_type if missing or ambiguous
    if not voucher_type or voucher_type not in ["Broker Purchase Entry", "Broker Sales Entry", "Broker Payment Entry", "Broker Receipt Entry"]:
        if voucher_no.startswith("BPE") or frappe.db.exists("Broker Purchase Entry", voucher_no):
            voucher_type = "Broker Purchase Entry"
        elif voucher_no.startswith("BSE") or frappe.db.exists("Broker Sales Entry", voucher_no):
            voucher_type = "Broker Sales Entry"
        elif voucher_no.startswith("BPMT") or frappe.db.exists("Broker Payment Entry", voucher_no):
            voucher_type = "Broker Payment Entry"
        elif voucher_no.startswith("BRCP") or frappe.db.exists("Broker Receipt Entry", voucher_no):
            voucher_type = "Broker Receipt Entry"
        else:
            for dt in ["Broker Purchase Entry", "Broker Sales Entry", "Broker Payment Entry", "Broker Receipt Entry"]:
                if frappe.db.exists(dt, voucher_no):
                    voucher_type = dt
                    break

    if not voucher_type or not frappe.db.exists(voucher_type, voucher_no):
        frappe.throw(_("Voucher {0} not found.").format(voucher_no))

    doc = frappe.get_doc(voucher_type, voucher_no)
    res = {
        "voucher_no": doc.name,
        "voucher_type": voucher_type,
        "is_settlement_entry": voucher_type in ["Broker Payment Entry", "Broker Receipt Entry"],
        "posting_date": str(doc.posting_date),
        "docstatus": doc.docstatus,
        "status": getattr(doc, "status", "Submitted") or "Submitted",
        "company": getattr(doc, "company", None),
        "remarks": getattr(doc, "remarks", None),
        "creation": str(doc.creation),
        "modified": str(doc.modified),
        "owner": doc.owner,
    }

    if voucher_type in ["Broker Purchase Entry", "Broker Sales Entry"]:
        res["broker"] = doc.broker
        res["broker_name"] = doc.broker_name or doc.broker
        res["party_name"] = getattr(doc, "party_name", None) or getattr(doc, "supplier_name" if voucher_type == "Broker Purchase Entry" else "customer_name", None)
        res["ref_no"] = getattr(doc, "ref_no", None)

        trade_amt = flt(getattr(doc, "trade_amount", 0))
        gst_amt = flt(getattr(doc, "total_gst_amount", 0))
        grand_tot = flt(getattr(doc, "grand_total", 0) or trade_amt + gst_amt)
        brk_amt = flt(getattr(doc, "brokerage_amount", 0))

        res["trade_amount"] = trade_amt
        res["total_gst_amount"] = gst_amt
        res["grand_total"] = grand_tot
        res["brokerage_amount"] = brk_amt

        res["settlement_status"] = getattr(doc, "settlement_status", "Pending") or "Pending"
        res["settled_amount"] = flt(getattr(doc, "settled_amount", 0))
        res["outstanding_amount"] = flt(getattr(doc, "outstanding_amount", max(0.0, grand_tot - res["settled_amount"])))
        res["settlement_date"] = str(getattr(doc, "settlement_date", "") or "")

        items = []
        if getattr(doc, "items", None) and len(doc.items) > 0:
            for itm in doc.items:
                items.append({
                    "item": itm.item,
                    "item_name": itm.item_name or itm.item,
                    "hsn_code": getattr(itm, "hsn_code", None),
                    "stock_group": getattr(itm, "stock_group", None),
                    "quantity": flt(itm.quantity),
                    "bags": flt(itm.bags),
                    "rate": flt(itm.rate),
                    "trade_amount": flt(itm.trade_amount),
                    "gst_rate": flt(getattr(itm, "gst_rate", 5.0)),
                    "cgst_rate": flt(getattr(itm, "cgst_rate", 2.5)),
                    "cgst_amount": flt(getattr(itm, "cgst_amount", 0)),
                    "sgst_rate": flt(getattr(itm, "sgst_rate", 2.5)),
                    "sgst_amount": flt(getattr(itm, "sgst_amount", 0)),
                    "total_gst_amount": flt(getattr(itm, "total_gst_amount", 0)),
                    "grand_total": flt(getattr(itm, "grand_total", 0)),
                    "brokerage_method": getattr(itm, "brokerage_method", None),
                    "brokerage_rate": flt(getattr(itm, "brokerage_rate", 0)),
                    "brokerage_amount": flt(getattr(itm, "brokerage_amount", 0)),
                    "rate_source": getattr(itm, "rate_source", None),
                })
        else:
            items.append({
                "item": getattr(doc, "item", "Trade Commodity"),
                "item_name": getattr(doc, "item_name", getattr(doc, "item", "Trade Commodity")),
                "hsn_code": getattr(doc, "hsn_code", None),
                "stock_group": getattr(doc, "stock_group", "Sugar"),
                "quantity": flt(getattr(doc, "quantity", 0)),
                "bags": flt(getattr(doc, "bags", 0)),
                "rate": flt(getattr(doc, "rate", 0)),
                "trade_amount": trade_amt,
                "gst_rate": flt(getattr(doc, "gst_rate", 5.0)),
                "cgst_rate": flt(getattr(doc, "cgst_rate", 2.5)),
                "cgst_amount": flt(getattr(doc, "cgst_amount", 0)),
                "sgst_rate": flt(getattr(doc, "sgst_rate", 2.5)),
                "sgst_amount": flt(getattr(doc, "sgst_amount", 0)),
                "total_gst_amount": gst_amt,
                "grand_total": grand_tot,
                "brokerage_method": getattr(doc, "brokerage_method", None),
                "brokerage_rate": flt(getattr(doc, "brokerage_rate", 0)),
                "brokerage_amount": brk_amt,
                "rate_source": getattr(doc, "rate_source", None),
            })
        res["items"] = items

        ledger_info = get_voucher_payment_details(voucher_type=voucher_type, voucher_no=voucher_no)
        res["settlement_entries"] = ledger_info.get("entries", [])
        res["financials"] = ledger_info.get("financials", {})

    elif voucher_type in ["Broker Payment Entry", "Broker Receipt Entry"]:
        res["broker"] = doc.broker
        res["broker_name"] = doc.broker_name or doc.broker
        res["party_type"] = getattr(doc, "party_type", None)
        res["target_voucher_type"] = getattr(doc, "voucher_type", None)
        res["target_voucher_no"] = getattr(doc, "voucher_no", None)
        res["voucher_total_amount"] = flt(getattr(doc, "voucher_total_amount", 0))
        res["previously_paid_amount"] = flt(getattr(doc, "previously_paid_amount", 0))
        res["current_balance_amount"] = flt(getattr(doc, "current_balance_amount", 0))
        res["amount"] = flt(getattr(doc, "amount", 0))
        res["payment_mode"] = getattr(doc, "payment_mode", "Bank Transfer")
        res["reference_no"] = getattr(doc, "reference_no", None)
        res["reference_date"] = str(getattr(doc, "reference_date", "") or "")
        res["total_paid_after"] = flt(getattr(doc, "total_paid_after", 0))
        res["balance_amount"] = flt(getattr(doc, "balance_amount", 0))

    return res


@frappe.whitelist(methods=["POST"], allow_guest=True)
def save_payment_entry(data=None):
    """
    Saves and submits a new Broker Payment Entry.
    Automatically recalculates voucher settled_amount and outstanding_amount.
    """
    if isinstance(data, str):
        payload = json.loads(data)
    else:
        payload = data or frappe.form_dict

    doc = frappe.new_doc("Broker Payment Entry")
    doc.posting_date = payload.get("posting_date") or nowdate()
    comp = payload.get("company") or frappe.defaults.get_user_default("company")
    if not comp and frappe.db.exists("DocType", "Company"):
        comps = frappe.get_all("Company", pluck="name")
        comp = comps[0] if comps else None
    doc.company = comp or "Default Company"

    doc.broker = payload.get("broker")
    doc.broker_name = payload.get("broker_name") or frappe.db.get_value("Brokers", doc.broker, "broker_name") or doc.broker
    doc.party_type = payload.get("party_type") or "Broker"
    doc.voucher_type = payload.get("voucher_type") or "Broker Purchase Entry"
    doc.voucher_no = payload.get("voucher_no")
    pm = payload.get("payment_mode") or "Bank Transfer"
    if pm in ("RTGS/NEFT", "RTGS-NEFT", "RTGS"):
        pm = "RTGS / NEFT"
    doc.payment_mode = pm
    doc.reference_no = payload.get("reference_no")
    doc.reference_date = payload.get("reference_date") or None
    doc.amount = flt(payload.get("amount"))
    doc.remarks = payload.get("remarks")

    doc.flags.ignore_permissions = True
    doc.insert()
    if payload.get("submit", True):
        doc.submit()

    frappe.db.commit()
    return doc.as_dict()


@frappe.whitelist(methods=["POST"], allow_guest=True)
def save_receipt_entry(data=None):
    """
    Saves and submits a new Broker Receipt Entry.
    Automatically recalculates voucher settled_amount and outstanding_amount.
    """
    if isinstance(data, str):
        payload = json.loads(data)
    else:
        payload = data or frappe.form_dict

    doc = frappe.new_doc("Broker Receipt Entry")
    doc.posting_date = payload.get("posting_date") or nowdate()
    comp = payload.get("company") or frappe.defaults.get_user_default("company")
    if not comp and frappe.db.exists("DocType", "Company"):
        comps = frappe.get_all("Company", pluck="name")
        comp = comps[0] if comps else None
    doc.company = comp or "Default Company"

    doc.broker = payload.get("broker")
    doc.broker_name = payload.get("broker_name") or frappe.db.get_value("Brokers", doc.broker, "broker_name") or doc.broker
    doc.party_type = payload.get("party_type") or "Broker"
    doc.voucher_type = payload.get("voucher_type") or "Broker Sales Entry"
    doc.voucher_no = payload.get("voucher_no")
    pm = payload.get("payment_mode") or "Bank Transfer"
    if pm in ("RTGS/NEFT", "RTGS-NEFT", "RTGS"):
        pm = "RTGS / NEFT"
    doc.payment_mode = pm
    doc.reference_no = payload.get("reference_no")
    doc.reference_date = payload.get("reference_date") or None
    doc.amount = flt(payload.get("amount"))
    doc.remarks = payload.get("remarks")

    doc.flags.ignore_permissions = True
    doc.insert()
    if payload.get("submit", True):
        doc.submit()

    frappe.db.commit()
    return doc.as_dict()


@frappe.whitelist(methods=["GET", "POST"], allow_guest=True)
def get_payment_register(from_date=None, to_date=None, broker=None, voucher_no=None, payment_mode=None, status=None, query=None, limit=200):
    """
    Returns Payment Register with:
    - payment records
    - voucher tracking: total_amount, previously_paid, amount_paid, balance_amount
    - KPI statistics
    """
    filters = {}
    if from_date and to_date:
        filters["posting_date"] = ["between", [from_date, to_date]]
    elif from_date:
        filters["posting_date"] = [">=", from_date]
    elif to_date:
        filters["posting_date"] = ["<=", to_date]

    if broker:
        filters["broker"] = broker
    if voucher_no:
        filters["voucher_no"] = voucher_no
    if payment_mode and payment_mode != "All":
        filters["payment_mode"] = payment_mode
    if status and status != "All":
        filters["status"] = status

    fields = [
        "name", "posting_date", "company", "status", "docstatus",
        "broker", "broker_name", "party_type",
        "voucher_type", "voucher_no", "voucher_total_amount",
        "previously_paid_amount", "current_balance_amount",
        "amount", "payment_mode", "reference_no", "reference_date",
        "total_paid_after", "balance_amount", "remarks", "creation"
    ]

    records = frappe.get_all(
        "Broker Payment Entry",
        filters=filters,
        fields=fields,
        order_by="posting_date desc, creation desc",
        limit=int(limit or 200)
    )

    if query:
        q_lower = query.lower()
        records = [
            r for r in records
            if q_lower in (r.name or "").lower() or
               q_lower in (r.broker_name or "").lower() or
               q_lower in (r.voucher_no or "").lower() or
               q_lower in (r.reference_no or "").lower() or
               q_lower in (r.payment_mode or "").lower()
        ]

    total_amount = sum(flt(r.amount) for r in records if r.docstatus == 1)
    unique_brokers = set(r.broker for r in records if r.broker)
    mode_counts = {}
    for r in records:
        m = r.payment_mode or "Other"
        if m not in mode_counts:
            mode_counts[m] = {"count": 0, "amount": 0.0}
        mode_counts[m]["count"] += 1
        if r.docstatus == 1:
            mode_counts[m]["amount"] += flt(r.amount)

    for m in mode_counts:
        mode_counts[m]["amount"] = round(mode_counts[m]["amount"], 2)

    return {
        "records": records,
        "summary": {
            "total_payments_amount": round(total_amount, 2),
            "total_entries": len(records),
            "submitted_entries": sum(1 for r in records if r.docstatus == 1),
            "unique_brokers_count": len(unique_brokers),
            "average_payment": round(total_amount / max(1, sum(1 for r in records if r.docstatus == 1)), 2),
            "mode_breakdown": mode_counts,
        }
    }


@frappe.whitelist(methods=["GET", "POST"], allow_guest=True)
def get_receipt_register(from_date=None, to_date=None, broker=None, voucher_no=None, payment_mode=None, status=None, query=None, limit=200):
    """
    Returns Receipt Register with:
    - receipt records
    - voucher tracking: total_amount, previously_paid, amount_received, balance_amount
    - KPI statistics
    """
    filters = {}
    if from_date and to_date:
        filters["posting_date"] = ["between", [from_date, to_date]]
    elif from_date:
        filters["posting_date"] = [">=", from_date]
    elif to_date:
        filters["posting_date"] = ["<=", to_date]

    if broker:
        filters["broker"] = broker
    if voucher_no:
        filters["voucher_no"] = voucher_no
    if payment_mode and payment_mode != "All":
        filters["payment_mode"] = payment_mode
    if status and status != "All":
        filters["status"] = status

    fields = [
        "name", "posting_date", "company", "status", "docstatus",
        "broker", "broker_name", "party_type",
        "voucher_type", "voucher_no", "voucher_total_amount",
        "previously_paid_amount", "current_balance_amount",
        "amount", "payment_mode", "reference_no", "reference_date",
        "total_paid_after", "balance_amount", "remarks", "creation"
    ]

    records = frappe.get_all(
        "Broker Receipt Entry",
        filters=filters,
        fields=fields,
        order_by="posting_date desc, creation desc",
        limit=int(limit or 200)
    )

    if query:
        q_lower = query.lower()
        records = [
            r for r in records
            if q_lower in (r.name or "").lower() or
               q_lower in (r.broker_name or "").lower() or
               q_lower in (r.voucher_no or "").lower() or
               q_lower in (r.reference_no or "").lower() or
               q_lower in (r.payment_mode or "").lower()
        ]

    total_amount = sum(flt(r.amount) for r in records if r.docstatus == 1)
    unique_brokers = set(r.broker for r in records if r.broker)
    mode_counts = {}
    for r in records:
        m = r.payment_mode or "Other"
        if m not in mode_counts:
            mode_counts[m] = {"count": 0, "amount": 0.0}
        mode_counts[m]["count"] += 1
        if r.docstatus == 1:
            mode_counts[m]["amount"] += flt(r.amount)

    for m in mode_counts:
        mode_counts[m]["amount"] = round(mode_counts[m]["amount"], 2)

    return {
        "records": records,
        "summary": {
            "total_receipts_amount": round(total_amount, 2),
            "total_entries": len(records),
            "submitted_entries": sum(1 for r in records if r.docstatus == 1),
            "unique_brokers_count": len(unique_brokers),
            "average_receipt": round(total_amount / max(1, sum(1 for r in records if r.docstatus == 1)), 2),
            "mode_breakdown": mode_counts,
        }
    }


# ==============================================================================
# QUOTATION MODULE MASTERS & LOGS SUBSYSTEM
# ==============================================================================

def ensure_quotation_masters_seed():
    """
    Populate default seed records for Quotation Masters if they don't already exist,
    matching the reference Tally Prime screens exactly.
    """
    # 1. Container Types: 20 Feet, 40 Feet, 60 Feet
    default_containers = ["20 Feet", "40 Feet", "60 Feet"]
    for ct in default_containers:
        if not frappe.db.exists("Quotation Container Type", ct):
            doc = frappe.get_doc({
                "doctype": "Quotation Container Type",
                "container_type": ct,
                "is_active": 1,
                "description": f"Standard {ct} Cargo Shipping Container",
            })
            doc.insert(ignore_permissions=True)

    # 2. Port Master: Mundra, JNPT, JEBEL ALI, COLOMBO, PENANG, BAHRAIN
    default_ports = [
        {"port_name": "Mundra", "country_name": "India"},
        {"port_name": "JNPT", "country_name": "India"},
        {"port_name": "JEBEL ALI", "country_name": "India"},
        {"port_name": "COLOMBO", "country_name": "UAE"},
        {"port_name": "PENANG", "country_name": "UAE"},
        {"port_name": "BAHRAIN", "country_name": "UAE"},
    ]
    for p in default_ports:
        if not frappe.db.exists("Quotation Port", p["port_name"]):
            doc = frappe.get_doc({
                "doctype": "Quotation Port",
                "port_name": p["port_name"],
                "country_name": p["country_name"],
                "is_active": 1,
            })
            doc.insert(ignore_permissions=True)

    # 3. Container Expenses
    default_expenses = [
        {"port": "JEBEL ALI", "expense_20_ft": 20.00, "expense_40_ft": 58.00, "expense_60_ft": 30.00},
        {"port": "JNPT", "expense_20_ft": 30.00, "expense_40_ft": 60.00, "expense_60_ft": 70.00},
    ]
    for exp in default_expenses:
        if frappe.db.exists("Quotation Port", exp["port"]) and not frappe.db.exists("Quotation Container Expense", exp["port"]):
            doc = frappe.get_doc({
                "doctype": "Quotation Container Expense",
                "port": exp["port"],
                "expense_20_ft": exp["expense_20_ft"],
                "expense_40_ft": exp["expense_40_ft"],
                "expense_60_ft": exp["expense_60_ft"],
                "currency": "INR",
            })
            doc.insert(ignore_permissions=True)

    # 4. Port Freight Types: 20 JNPT, 40 JNPT, 20 MUNDRA, 40 MUNDRA, 20 KANDALA, 40 KANDALA
    default_pft = [
        "20 JNPT", "40 JNPT", "20 MUNDRA", "40 MUNDRA", "20 KANDALA", "40 KANDALA"
    ]
    for pft in default_pft:
        if not frappe.db.exists("Quotation Port Freight Type", pft):
            doc = frappe.get_doc({
                "doctype": "Quotation Port Freight Type",
                "port_freight_name": pft,
                "is_active": 1,
            })
            doc.insert(ignore_permissions=True)

    # 5. Port Wise Freight Master: PENANG, COLOMBO
    default_pwf = [
        {
            "port": "PENANG",
            "country": "UAE",
            "has_log": 1,
            "rates": [
                {"freight_type": "20 JNPT", "freight": 50.00},
                {"freight_type": "40 JNPT", "freight": 100.00},
                {"freight_type": "20 MUNDRA", "freight": 200.00},
                {"freight_type": "40 MUNDRA", "freight": 400.00},
                {"freight_type": "20 KANDALA", "freight": 150.00},
                {"freight_type": "40 KANDALA", "freight": 300.00},
            ]
        },
        {
            "port": "COLOMBO",
            "country": "Sri Lanka",
            "has_log": 1,
            "rates": [
                {"freight_type": "20 JNPT", "freight": 60.00},
                {"freight_type": "40 JNPT", "freight": 120.00},
                {"freight_type": "20 MUNDRA", "freight": 210.00},
                {"freight_type": "40 MUNDRA", "freight": 420.00},
                {"freight_type": "20 KANDALA", "freight": 160.00},
                {"freight_type": "40 KANDALA", "freight": 320.00},
            ]
        }
    ]
    for pwf in default_pwf:
        if frappe.db.exists("Quotation Port", pwf["port"]) and not frappe.db.exists("Quotation Port Wise Freight", pwf["port"]):
            doc = frappe.get_doc({
                "doctype": "Quotation Port Wise Freight",
                "port": pwf["port"],
                "country": pwf["country"],
                "has_log": pwf["has_log"],
                "rates": pwf["rates"],
            })
            doc.insert(ignore_permissions=True)

    # 6. Quotation Stock Item (Custom items NOT connected to Brokerage Inventory/Ledgers)
    default_items = [
        {"product_name": "Moong Dal SMALL", "sorting_number": 1},
        {"product_name": "Moong Dal BOLD", "sorting_number": 1},
        {"product_name": "Moong Dal Sortex", "sorting_number": 1},
        {"product_name": "Moong Dal Bold Sortex", "sorting_number": 1},
        {"product_name": "Toor Dal Indian Fatka Quality", "sorting_number": 2},
        {"product_name": "Toor Dal Indian SAWA", "sorting_number": 2},
        {"product_name": "Toor Dal Imported Fatka Quality", "sorting_number": 2},
        {"product_name": "Toor Dal Imported Sawa Quality", "sorting_number": 2},
        {"product_name": "Urid Polished", "sorting_number": 3},
        {"product_name": "Urid Chilki ( Urid Split )", "sorting_number": 3},
        {"product_name": "Urid Dal FAQ Sortex", "sorting_number": 3},
        {"product_name": "*Urid Dal *BOLD*", "sorting_number": 3},
        {"product_name": "*Urid Gota Bold*", "sorting_number": 3},
        {"product_name": "*Masoor Dal Sortex Water Polished*", "sorting_number": 3},
        {"product_name": "*Masoor Gota Water Polished*", "sorting_number": 3},
        {"product_name": "*Chana Dal Sortex 2023 crop*", "sorting_number": 3},
        {"product_name": "*CHANA SORTEX wewils 0*", "sorting_number": 3},
        {"product_name": "*MOTH WHOLE POLISHED MEDIUM BOLD SORTEX*", "sorting_number": 4},
        {"product_name": "*Red Chawali Sortex*", "sorting_number": 4},
        {"product_name": "Masoor Dal BOLD Sortex", "sorting_number": 4},
        {"product_name": "Masoor Dal Small Sortex", "sorting_number": 4},
        {"product_name": "Roasted gram whole with skin salted Regular size", "sorting_number": 5},
        {"product_name": "MOSAMBI CHANA", "sorting_number": 5},
        {"product_name": "*Chick Peas 42/44*", "sorting_number": 6},
        {"product_name": "*Chick Peas 44/46*", "sorting_number": 6},
        {"product_name": "*Chick Peas 58/60*", "sorting_number": 6},
        {"product_name": "*Chick Peas 75/80 Maharastra 2023 crop*", "sorting_number": 6},
        {"product_name": "*Chick Peas 80/85 2023 crop*", "sorting_number": 6},
        {"product_name": "Chick Peas 100/110 DEFECT 5%", "sorting_number": 6},
        {"product_name": "*Hulled Sesame Seeds Sortex Clean 99.95*", "sorting_number": 7},
        {"product_name": "*Hulled Sesame Seeds Sortex Clean 99.97*", "sorting_number": 7},
    ]
    for itm in default_items:
        if not frappe.db.exists("Quotation Stock Item", itm["product_name"]):
            doc = frappe.get_doc({
                "doctype": "Quotation Stock Item",
                "product_name": itm["product_name"],
                "sorting_number": itm["sorting_number"],
                "is_active": 1,
            })
            doc.insert(ignore_permissions=True)

    frappe.db.commit()


@frappe.whitelist(methods=["GET", "POST"], allow_guest=True)
def get_quotation_masters(master_type=None):
    """
    Returns full lists of all quotation module masters.
    Automatically seeds initial dataset if empty.
    """
    ensure_quotation_masters_seed()

    res = {}
    # 1. Container Types
    res["container_types"] = frappe.get_all(
        "Quotation Container Type",
        fields=["name", "container_type", "is_active", "description"],
        order_by="creation asc"
    )

    # 2. Port Master
    res["ports"] = frappe.get_all(
        "Quotation Port",
        fields=["name", "port_name", "country_name", "is_active"],
        order_by="creation asc"
    )

    # 3. Container Expenses
    res["container_expenses"] = frappe.get_all(
        "Quotation Container Expense",
        fields=["name", "port", "expense_20_ft", "expense_40_ft", "expense_60_ft", "currency", "remarks"],
        order_by="creation asc"
    )

    # 4. Port Freight Type
    res["port_freight_types"] = frappe.get_all(
        "Quotation Port Freight Type",
        fields=["name", "port_freight_name", "is_active"],
        order_by="creation asc"
    )

    # 5. Port Wise Freight Master with child table rates
    pwf_list = frappe.get_all(
        "Quotation Port Wise Freight",
        fields=["name", "port", "country", "has_log"],
        order_by="creation asc"
    )
    for pw in pwf_list:
        doc = frappe.get_doc("Quotation Port Wise Freight", pw.name)
        pw["rates"] = [
            {"freight_type": r.freight_type, "freight": flt(r.freight)}
            for r in (doc.rates or [])
        ]
    res["port_wise_freights"] = pwf_list

    # 6. Quotation Stock Items (Custom Items)
    res["stock_items"] = frappe.get_all(
        "Quotation Stock Item",
        fields=["name", "product_name", "sorting_number", "is_active", "notes"],
        order_by="sorting_number asc, product_name asc"
    )

    return res


@frappe.whitelist(methods=["POST"], allow_guest=True)
def save_quotation_container_type(data=None):
    if isinstance(data, str):
        data = json.loads(data)
    else:
        data = data or frappe.form_dict

    name = data.get("name") or data.get("container_type")
    if not name:
        frappe.throw(_("Container Type is required."))

    if frappe.db.exists("Quotation Container Type", name):
        doc = frappe.get_doc("Quotation Container Type", name)
        doc.description = data.get("description", doc.description)
        doc.is_active = int(data.get("is_active", doc.is_active))
        doc.save(ignore_permissions=True)
    else:
        doc = frappe.get_doc({
            "doctype": "Quotation Container Type",
            "container_type": name,
            "description": data.get("description"),
            "is_active": int(data.get("is_active", 1)),
        })
        doc.insert(ignore_permissions=True)

    frappe.db.commit()
    return doc.as_dict()


@frappe.whitelist(methods=["POST"], allow_guest=True)
def delete_quotation_container_type(name=None):
    name = name or frappe.form_dict.get("name")
    if name and frappe.db.exists("Quotation Container Type", name):
        frappe.delete_doc("Quotation Container Type", name, ignore_permissions=True)
        frappe.db.commit()
    return {"success": True}


@frappe.whitelist(methods=["POST"], allow_guest=True)
def save_quotation_port(data=None):
    if isinstance(data, str):
        data = json.loads(data)
    else:
        data = data or frappe.form_dict

    name = data.get("name") or data.get("port_name")
    if not name:
        frappe.throw(_("Port Name is required."))

    if frappe.db.exists("Quotation Port", name):
        doc = frappe.get_doc("Quotation Port", name)
        doc.country_name = data.get("country_name", doc.country_name)
        doc.is_active = int(data.get("is_active", doc.is_active))
        doc.save(ignore_permissions=True)
    else:
        doc = frappe.get_doc({
            "doctype": "Quotation Port",
            "port_name": name,
            "country_name": data.get("country_name") or "India",
            "is_active": int(data.get("is_active", 1)),
        })
        doc.insert(ignore_permissions=True)

    frappe.db.commit()
    return doc.as_dict()


@frappe.whitelist(methods=["POST"], allow_guest=True)
def delete_quotation_port(name=None):
    name = name or frappe.form_dict.get("name")
    if name and frappe.db.exists("Quotation Port", name):
        frappe.delete_doc("Quotation Port", name, ignore_permissions=True)
        frappe.db.commit()
    return {"success": True}


@frappe.whitelist(methods=["POST"], allow_guest=True)
def save_quotation_container_expense(data=None):
    if isinstance(data, str):
        data = json.loads(data)
    else:
        data = data or frappe.form_dict

    port = data.get("port")
    if not port:
        frappe.throw(_("Port is required."))

    if not frappe.db.exists("Quotation Port", port):
        frappe.get_doc({"doctype": "Quotation Port", "port_name": port, "country_name": "India"}).insert(ignore_permissions=True)

    if frappe.db.exists("Quotation Container Expense", port):
        doc = frappe.get_doc("Quotation Container Expense", port)
    else:
        doc = frappe.new_doc("Quotation Container Expense")
        doc.port = port

    doc.expense_20_ft = flt(data.get("expense_20_ft", 0))
    doc.expense_40_ft = flt(data.get("expense_40_ft", 0))
    doc.expense_60_ft = flt(data.get("expense_60_ft", 0))
    doc.currency = data.get("currency") or "INR"
    doc.remarks = data.get("remarks")
    doc.save(ignore_permissions=True)
    frappe.db.commit()
    return doc.as_dict()


@frappe.whitelist(methods=["POST"], allow_guest=True)
def delete_quotation_container_expense(name=None):
    name = name or frappe.form_dict.get("name")
    if name and frappe.db.exists("Quotation Container Expense", name):
        frappe.delete_doc("Quotation Container Expense", name, ignore_permissions=True)
        frappe.db.commit()
    return {"success": True}


@frappe.whitelist(methods=["POST"], allow_guest=True)
def save_quotation_port_freight_type(data=None):
    if isinstance(data, str):
        data = json.loads(data)
    else:
        data = data or frappe.form_dict

    name = data.get("name") or data.get("port_freight_name")
    if not name:
        frappe.throw(_("Port Freight Name is required."))

    if frappe.db.exists("Quotation Port Freight Type", name):
        doc = frappe.get_doc("Quotation Port Freight Type", name)
        doc.is_active = int(data.get("is_active", doc.is_active))
        doc.save(ignore_permissions=True)
    else:
        doc = frappe.get_doc({
            "doctype": "Quotation Port Freight Type",
            "port_freight_name": name,
            "is_active": int(data.get("is_active", 1)),
        })
        doc.insert(ignore_permissions=True)

    frappe.db.commit()
    return doc.as_dict()


@frappe.whitelist(methods=["POST"], allow_guest=True)
def delete_quotation_port_freight_type(name=None):
    name = name or frappe.form_dict.get("name")
    if name and frappe.db.exists("Quotation Port Freight Type", name):
        frappe.delete_doc("Quotation Port Freight Type", name, ignore_permissions=True)
        frappe.db.commit()
    return {"success": True}


@frappe.whitelist(methods=["POST"], allow_guest=True)
def save_quotation_port_wise_freight(data=None):
    if isinstance(data, str):
        data = json.loads(data)
    else:
        data = data or frappe.form_dict

    port = data.get("port")
    if not port:
        frappe.throw(_("Port is required."))

    country = data.get("country")
    if not country and frappe.db.exists("Quotation Port", port):
        country = frappe.db.get_value("Quotation Port", port, "country_name")

    if frappe.db.exists("Quotation Port Wise Freight", port):
        doc = frappe.get_doc("Quotation Port Wise Freight", port)
    else:
        doc = frappe.new_doc("Quotation Port Wise Freight")
        doc.port = port

    doc.country = country or "India"
    doc.has_log = int(data.get("has_log", 1))

    # Update rates table
    doc.rates = []
    rates = data.get("rates") or []
    for r in rates:
        f_type = r.get("freight_type") or r.get("port_freight_type")
        if f_type:
            f_val = r.get("freight")
            if f_val is None:
                f_val = r.get("freight_rate", 0)
            doc.append("rates", {
                "freight_type": f_type,
                "freight": flt(f_val),
            })

    doc.save(ignore_permissions=True)
    frappe.db.commit()

    res = doc.as_dict()
    res["rates"] = [{"freight_type": r.freight_type, "freight": flt(r.freight)} for r in doc.rates]
    return res


@frappe.whitelist(methods=["POST"], allow_guest=True)
def delete_quotation_port_wise_freight(name=None):
    name = name or frappe.form_dict.get("name")
    if name and frappe.db.exists("Quotation Port Wise Freight", name):
        frappe.delete_doc("Quotation Port Wise Freight", name, ignore_permissions=True)
        frappe.db.commit()
    return {"success": True}


@frappe.whitelist(methods=["POST"], allow_guest=True)
def save_quotation_stock_item(data=None):
    """
    Saves a custom Quotation Stock Item.
    Isolated from Brokerage inventory items and GL ledgers.
    """
    if isinstance(data, str):
        data = json.loads(data)
    else:
        data = data or frappe.form_dict

    name = data.get("name") or data.get("product_name")
    if not name:
        frappe.throw(_("Product Name is required."))

    if frappe.db.exists("Quotation Stock Item", name):
        doc = frappe.get_doc("Quotation Stock Item", name)
        doc.sorting_number = int(data.get("sorting_number", doc.sorting_number or 1))
        doc.is_active = int(data.get("is_active", doc.is_active))
        doc.notes = data.get("notes", doc.notes)
        doc.save(ignore_permissions=True)
    else:
        doc = frappe.get_doc({
            "doctype": "Quotation Stock Item",
            "product_name": name,
            "sorting_number": int(data.get("sorting_number", 1)),
            "is_active": int(data.get("is_active", 1)),
            "notes": data.get("notes"),
        })
        doc.insert(ignore_permissions=True)

    frappe.db.commit()
    return doc.as_dict()


@frappe.whitelist(methods=["POST"], allow_guest=True)
def delete_quotation_stock_item(name=None):
    name = name or frappe.form_dict.get("name")
    if name and frappe.db.exists("Quotation Stock Item", name):
        frappe.delete_doc("Quotation Stock Item", name, ignore_permissions=True)
        frappe.db.commit()
    return {"success": True}






