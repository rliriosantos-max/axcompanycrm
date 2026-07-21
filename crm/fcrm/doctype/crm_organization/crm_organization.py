# Copyright (c) 2023, Frappe Technologies Pvt. Ltd. and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document

from crm.fcrm.doctype.crm_status_change_log.crm_status_change_log import add_status_change_log


class CRMOrganization(Document):
	# begin: auto-generated types
	# This code is auto-generated. Do not modify anything in this block.

	from typing import TYPE_CHECKING

	if TYPE_CHECKING:
		from frappe.types import DF

		from crm.fcrm.doctype.crm_status_change_log.crm_status_change_log import CRMStatusChangeLog

		address: DF.Link | None
		decisor_cargo: DF.Data | None
		decisor_email: DF.Data | None
		decisor_linkedin: DF.Data | None
		decisor_whatsapp: DF.Data | None
		in_inbox: DF.Check
		industry: DF.Link | None
		is_priority_today: DF.Check
		next_follow_up_date: DF.Date | None
		no_of_employees: DF.Literal["1-10", "11-50", "51-200", "201-500", "501-1000", "1000+"]
		observacoes: DF.SmallText | None
		organization_logo: DF.AttachImage | None
		organization_name: DF.Data | None
		primary_contact: DF.Link | None
		responsavel: DF.Link | None
		status: DF.Link | None
		status_change_log: DF.Table[CRMStatusChangeLog]
		territory: DF.Link | None
		website: DF.Data | None
	# end: auto-generated types

	def validate(self):
		self.validate_status()
		if self.has_value_changed("status"):
			add_status_change_log(self)
			if self.in_inbox:
				self.in_inbox = 0

	def after_insert(self):
		# Auto-enrich a new Organization from its website (best-effort, background job).
		from crm.domain_enrichment.tasks import auto_enrich_on_create

		auto_enrich_on_create(self)

	def validate_status(self):
		if self.is_new() and not self.status:
			if frappe.db.exists("CRM Deal Status", "🔎 Pesquisa"):
				self.status = "🔎 Pesquisa"
			else:
				open_status = frappe.get_all("CRM Deal Status", {"type": "Open"}, pluck="name")
				if open_status:
					self.status = open_status[0]

	@staticmethod
	def default_list_data():
		columns = [
			{"label": "Empresa", "type": "Data", "key": "organization_name", "width": "14rem"},
			{"label": "Segmento", "type": "Link", "key": "industry", "options": "CRM Industry", "width": "10rem"},
			{"label": "Cidade", "type": "Data", "key": "cidade", "width": "8rem"},
			{"label": "Estado", "type": "Data", "key": "estado", "width": "6rem"},
			{"label": "Funcionários", "type": "Select", "key": "no_of_employees", "width": "8rem"},
			{"label": "Site", "type": "Data", "key": "website", "width": "10rem"},
			{"label": "Decisor", "type": "Link", "key": "primary_contact", "options": "Contact", "width": "10rem"},
			{"label": "Cargo", "type": "Data", "key": "decisor_cargo", "width": "10rem"},
			{"label": "Email", "type": "Data", "key": "decisor_email", "width": "12rem"},
			{"label": "WhatsApp", "type": "Data", "key": "decisor_whatsapp", "width": "9rem"},
			{"label": "LinkedIn", "type": "Data", "key": "decisor_linkedin", "width": "10rem"},
			{"label": "Status", "type": "Link", "key": "status", "options": "CRM Deal Status", "width": "10rem"},
			{"label": "Próximo Follow-up", "type": "Date", "key": "next_follow_up_date", "width": "9rem"},
			{"label": "Responsável", "type": "Link", "key": "responsavel", "options": "User", "width": "10rem"},
			{"label": "Observações", "type": "Small Text", "key": "observacoes", "width": "14rem"},
		]
		rows = [
			"name",
			"organization_name",
			"organization_logo",
			"industry",
			"cidade",
			"estado",
			"no_of_employees",
			"website",
			"primary_contact",
			"decisor_cargo",
			"decisor_email",
			"decisor_whatsapp",
			"decisor_linkedin",
			"status",
			"next_follow_up_date",
			"responsavel",
			"observacoes",
			"modified",
		]
		return {"columns": columns, "rows": rows}

	@staticmethod
	def default_kanban_settings():
		return {
			"column_field": "status",
			"title_field": "organization_name",
			"kanban_fields": '["decisor_cargo", "decisor_email", "next_follow_up_date", "responsavel", "modified"]',
		}
