# Copyright (c) 2024, Frappe Technologies Pvt. Ltd. and Contributors
# See license.txt


import frappe
from frappe.tests import IntegrationTestCase
from frappe.utils import add_days, get_first_day, get_last_day, nowdate

from crm.api.dashboard import (
	get_chart,
	get_conversion,
	get_dashboard,
	get_emails_received,
	get_emails_sent,
	get_followups_overdue,
	get_followups_today,
	get_meetings_scheduled,
	get_new_leads,
	get_researched_companies,
)


class TestDashboard(IntegrationTestCase):
	@classmethod
	def setUpClass(cls):
		super().setUpClass()

		cls.from_date = get_first_day(nowdate())
		cls.to_date = get_last_day(nowdate())
		cls.today = nowdate()

		cls.org_new = frappe.get_doc(
			{
				"doctype": "CRM Organization",
				"organization_name": "BDR Dashboard Test - New",
			}
		).insert(ignore_permissions=True)

		cls.org_researched = frappe.get_doc(
			{
				"doctype": "CRM Organization",
				"organization_name": "BDR Dashboard Test - Researched",
				"status": "📨 Primeiro Contato",
			}
		).insert(ignore_permissions=True)

		cls.org_followup_today = frappe.get_doc(
			{
				"doctype": "CRM Organization",
				"organization_name": "BDR Dashboard Test - Followup Today",
				"next_follow_up_date": cls.today,
			}
		).insert(ignore_permissions=True)

		cls.org_followup_overdue = frappe.get_doc(
			{
				"doctype": "CRM Organization",
				"organization_name": "BDR Dashboard Test - Followup Overdue",
				"next_follow_up_date": add_days(cls.today, -5),
				"status": "🔄 Follow-up",
			}
		).insert(ignore_permissions=True)

		cls.org_client = frappe.get_doc(
			{
				"doctype": "CRM Organization",
				"organization_name": "BDR Dashboard Test - Client",
				"status": "🎉 Cliente",
			}
		).insert(ignore_permissions=True)

	@classmethod
	def tearDownClass(cls):
		frappe.db.rollback()
		super().tearDownClass()

	def test_get_new_leads(self):
		result = get_new_leads(self.from_date, self.to_date)
		self.assertEqual(result["title"], "Leads novos")
		self.assertGreaterEqual(result["value"], 5)
		self.assertIn("delta", result)

	def test_get_researched_companies(self):
		result = get_researched_companies(self.from_date, self.to_date)
		self.assertEqual(result["title"], "Empresas pesquisadas")
		self.assertIsInstance(result["value"], (int, float))

	def test_get_followups_today(self):
		result = get_followups_today(self.from_date, self.to_date)
		self.assertEqual(result["title"], "Follow-ups hoje")
		self.assertGreaterEqual(result["value"], 1)

	def test_get_followups_overdue(self):
		result = get_followups_overdue(self.from_date, self.to_date)
		self.assertEqual(result["title"], "Follow-ups atrasados")
		self.assertGreaterEqual(result["value"], 1)

	def test_get_emails_sent(self):
		result = get_emails_sent(self.from_date, self.to_date)
		self.assertEqual(result["title"], "Emails enviados")
		self.assertIsInstance(result["value"], (int, float))

	def test_get_emails_received(self):
		result = get_emails_received(self.from_date, self.to_date)
		self.assertEqual(result["title"], "Respostas recebidas")
		self.assertIsInstance(result["value"], (int, float))

	def test_get_meetings_scheduled(self):
		result = get_meetings_scheduled(self.from_date, self.to_date)
		self.assertEqual(result["title"], "Reuniões marcadas")
		self.assertIsInstance(result["value"], (int, float))

	def test_get_conversion(self):
		result = get_conversion(self.from_date, self.to_date)
		self.assertEqual(result["title"], "Conversão")
		self.assertGreaterEqual(result["value"], 0)
		self.assertLessEqual(result["value"], 100)

	def test_get_dashboard(self):
		result = get_dashboard(self.from_date, self.to_date)
		self.assertIsInstance(result, list)
		self.assertGreater(len(result), 0)
		for item in result:
			self.assertIn("name", item)
			self.assertTrue(item["name"])

	def test_get_chart(self):
		result = get_chart("new_leads", "number", self.from_date, self.to_date)
		self.assertIn("value", result)
		self.assertIsInstance(result["value"], (int, float))

	def test_get_chart_invalid_name(self):
		result = get_chart("invalid_chart_name", "number", self.from_date, self.to_date)
		self.assertIsNotNone(result.get("error"))

	def test_empty_date_range(self):
		future_start = add_days(nowdate(), 365)
		future_end = add_days(nowdate(), 400)
		result = get_new_leads(future_start, future_end)
		self.assertEqual(result["value"], 0)
