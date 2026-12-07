"""Phase F: expenses (no account numbers), monthly admin prep on the billing page, worksheet present."""
from datetime import date
from decimal import Decimal
from pathlib import Path

from django.conf import settings
from django.core.exceptions import ValidationError

from clients.models import Expense

from .base import FlowbizTestCase


class AdminReadinessTests(FlowbizTestCase):
    def test_expense_refuses_account_numbers_and_non_positive(self):
        with self.assertRaises(ValidationError):
            Expense(spent_on=date(2026, 12, 1), supplier="s", description="d", category="tools", amount=Decimal("10"),
                    paid_from="Account 0123456789").full_clean()
        with self.assertRaises(ValidationError):
            Expense(spent_on=date(2026, 12, 1), supplier="s", description="d", category="tools", amount=Decimal("0"),
                    paid_from="M-Pesa (personal)").full_clean()

    def test_billing_page_monthly_prep(self):
        Expense.objects.create(spent_on=date(2026, 12, 2), supplier="Fictional ISP", description="Data bundle", category="phone_data",
                               amount=Decimal("1000"), paid_from="M-Pesa (personal)", is_synthetic=True)
        Expense.objects.create(spent_on=date(2026, 11, 2), supplier="Other month", description="x", category="tools",
                               amount=Decimal("5"), paid_from="cash", receipt_reference="r1", is_synthetic=True)
        self.client.force_login(self.founder)
        r = self.client.get("/billing/?month=2026-12")
        self.assertContains(r, "Phone and data")
        self.assertContains(r, "1 expense(s) without a receipt reference")
        self.assertNotContains(r, "Other month")
        self.assertEqual(self.client.get("/billing/?month=garbage").status_code, 200)

    def test_pricing_worksheet_is_committed(self):
        self.assertTrue((Path(settings.BASE_DIR) / "docs" / "admin" / "FLOWBIZ_pricing_and_capacity_worksheet.xlsx").exists())
