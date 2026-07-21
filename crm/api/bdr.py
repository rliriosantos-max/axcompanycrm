import frappe


def update_priority_today_flags():
	"""Daily job: marks CRM Organization records whose next follow-up is due today
	or overdue as 'is_priority_today', powering the Prioridade Hoje sidebar view.
	"""
	today = frappe.utils.nowdate()
	lost_won_statuses = frappe.get_all("CRM Deal Status", {"type": ["in", ["Won", "Lost"]]}, pluck="name")

	frappe.db.set_value(
		"CRM Organization",
		{"is_priority_today": 1},
		"is_priority_today",
		0,
	)

	filters = {
		"next_follow_up_date": ["<=", today],
	}
	if lost_won_statuses:
		filters["status"] = ["not in", lost_won_statuses]

	due_organizations = frappe.get_all("CRM Organization", filters=filters, pluck="name")
	for name in due_organizations:
		frappe.db.set_value("CRM Organization", name, "is_priority_today", 1)

	frappe.db.commit()
