# Copyright (c) 2026, Rohan Sapkale and contributors
# For license information, please see license.txt

from frappe.model.document import Document
from frappe.utils import flt


class DollarRateSettings(Document):
    def validate(self):
        if self.usd_to_inr_rate and flt(self.usd_to_inr_rate) > 0:
            self.inr_to_usd_rate = round(1.0 / flt(self.usd_to_inr_rate), 6)

