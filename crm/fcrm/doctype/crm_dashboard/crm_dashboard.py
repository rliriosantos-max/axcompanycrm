# Copyright (c) 2025, Frappe Technologies Pvt. Ltd. and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document


class CRMDashboard(Document):
	pass


def default_manager_dashboard_layout():
	"""
	Returns the default layout for the CRM Manager Dashboard.
	"""
	return '[{"name":"new_leads","type":"number_chart","tooltip":"Empresas criadas no período","layout":{"x":0,"y":0,"w":5,"h":3,"i":"new_leads"}},{"name":"researched_companies","type":"number_chart","tooltip":"Empresas já triadas (fora do Inbox)","layout":{"x":5,"y":0,"w":5,"h":3,"i":"researched_companies"}},{"name":"followups_today","type":"number_chart","tooltip":"Follow-ups marcados para hoje","layout":{"x":10,"y":0,"w":5,"h":3,"i":"followups_today"}},{"name":"followups_overdue","type":"number_chart","tooltip":"Follow-ups vencidos","layout":{"x":15,"y":0,"w":5,"h":3,"i":"followups_overdue"}},{"name":"emails_sent","type":"number_chart","tooltip":"Emails enviados no período","layout":{"x":0,"y":3,"w":5,"h":3,"i":"emails_sent"}},{"name":"emails_received","type":"number_chart","tooltip":"Respostas recebidas no período","layout":{"x":5,"y":3,"w":5,"h":3,"i":"emails_received"}},{"name":"meetings_scheduled","type":"number_chart","tooltip":"Reuniões marcadas no período","layout":{"x":10,"y":3,"w":5,"h":3,"i":"meetings_scheduled"}},{"name":"conversion","type":"number_chart","tooltip":"% de empresas que viraram Cliente","layout":{"x":15,"y":3,"w":5,"h":3,"i":"conversion"}}]'


def create_default_manager_dashboard(force=False):
	"""
	Creates the default CRM Manager Dashboard if it does not exist.
	"""
	if not frappe.db.exists("CRM Dashboard", "Manager Dashboard"):
		doc = frappe.new_doc("CRM Dashboard")
		doc.title = "Manager Dashboard"
		doc.layout = default_manager_dashboard_layout()
		doc.insert(ignore_permissions=True)
	else:
		doc = frappe.get_doc("CRM Dashboard", "Manager Dashboard")
		if force:
			doc.layout = default_manager_dashboard_layout()
			doc.save(ignore_permissions=True)
	return doc.layout
