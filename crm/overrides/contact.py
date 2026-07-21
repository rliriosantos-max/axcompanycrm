# import frappe
from frappe.contacts.doctype.contact.contact import Contact


class CustomContact(Contact):
	@staticmethod
	def default_list_data():
		columns = [
			{
				"label": "Nome",
				"type": "Data",
				"key": "full_name",
				"width": "14rem",
			},
			{
				"label": "Empresa",
				"type": "Data",
				"key": "company_name",
				"width": "12rem",
			},
			{
				"label": "Cargo",
				"type": "Data",
				"key": "designation",
				"width": "10rem",
			},
			{
				"label": "Telefone",
				"type": "Data",
				"key": "phone",
				"width": "9rem",
			},
			{
				"label": "WhatsApp",
				"type": "Data",
				"key": "mobile_no",
				"width": "9rem",
			},
			{
				"label": "Email",
				"type": "Data",
				"key": "email_id",
				"width": "12rem",
			},
			{
				"label": "LinkedIn",
				"type": "Data",
				"key": "crm_linkedin",
				"width": "10rem",
			},
			{
				"label": "Status",
				"type": "Link",
				"key": "crm_status",
				"options": "CRM Communication Status",
				"width": "9rem",
			},
			{
				"label": "Último Contato",
				"type": "Date",
				"key": "crm_last_contacted_on",
				"width": "8rem",
			},
			{
				"label": "Próximo Contato",
				"type": "Date",
				"key": "crm_next_contact_on",
				"width": "8rem",
			},
		]
		rows = [
			"name",
			"full_name",
			"company_name",
			"designation",
			"phone",
			"mobile_no",
			"email_id",
			"crm_linkedin",
			"crm_status",
			"crm_last_contacted_on",
			"crm_next_contact_on",
			"modified",
			"image",
		]
		return {"columns": columns, "rows": rows}
