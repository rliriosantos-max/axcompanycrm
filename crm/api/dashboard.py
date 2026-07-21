import json

import frappe
from frappe import _
from frappe.query_builder import Case, DocType
from frappe.query_builder.functions import Count

from crm.fcrm.doctype.crm_dashboard.crm_dashboard import create_default_manager_dashboard
from crm.utils import sales_user_only


@frappe.whitelist()
def reset_to_default():
	frappe.only_for("System Manager", True)
	create_default_manager_dashboard(force=True)


@frappe.whitelist()
@sales_user_only
def get_dashboard(from_date: str | None = None, to_date: str | None = None, user: str | None = None):
	"""
	Get the dashboard data for the CRM dashboard.
	"""

	if not from_date or not to_date:
		from_date = frappe.utils.get_first_day(from_date or frappe.utils.nowdate())
		to_date = frappe.utils.get_last_day(to_date or frappe.utils.nowdate())

	roles = frappe.get_roles(frappe.session.user)
	is_sales_manager = "Sales Manager" in roles or "System Manager" in roles
	is_sales_user = "Sales User" in roles and not is_sales_manager

	if is_sales_user:
		user = frappe.session.user

	dashboard = frappe.db.exists("CRM Dashboard", "Manager Dashboard")

	layout = []

	if not dashboard:
		layout = json.loads(create_default_manager_dashboard())
		frappe.db.commit()
	else:
		layout = json.loads(frappe.db.get_value("CRM Dashboard", "Manager Dashboard", "layout") or "[]")

	for l in layout:
		method_name = f"get_{l['name']}"
		if hasattr(frappe.get_attr("crm.api.dashboard"), method_name):
			method = getattr(frappe.get_attr("crm.api.dashboard"), method_name)
			l["data"] = method(from_date, to_date, user)
		else:
			l["data"] = None

	return layout


@frappe.whitelist()
@sales_user_only
def get_chart(
	name: str, type: str, from_date: str | None = None, to_date: str | None = None, user: str | None = None
):
	"""
	Get number chart data for the dashboard.
	"""
	if not from_date or not to_date:
		from_date = frappe.utils.get_first_day(from_date or frappe.utils.nowdate())
		to_date = frappe.utils.get_last_day(to_date or frappe.utils.nowdate())

	roles = frappe.get_roles(frappe.session.user)
	is_sales_manager = "Sales Manager" in roles or "System Manager" in roles
	is_sales_user = "Sales User" in roles and not is_sales_manager

	if is_sales_user:
		user = frappe.session.user

	method_name = f"get_{name}"
	if hasattr(frappe.get_attr("crm.api.dashboard"), method_name):
		method = getattr(frappe.get_attr("crm.api.dashboard"), method_name)
		return method(from_date, to_date, user)
	else:
		return {"error": _("Invalid chart name")}


def _period_counts(current_cond, prev_cond, Organization):
	query = frappe.qb.from_(Organization).select(
		Count(Case().when(current_cond, Organization.name).else_(None)).as_("current_count"),
		Count(Case().when(prev_cond, Organization.name).else_(None)).as_("prev_count"),
	)
	result = query.run(as_dict=True)
	current_count = result[0].current_count or 0
	prev_count = result[0].prev_count or 0
	delta = (current_count - prev_count) / prev_count * 100 if prev_count else 0
	return current_count, delta


def get_new_leads(from_date: str | None = None, to_date: str | None = None, user: str | None = None):
	"""Leads novos: empresas criadas no periodo."""
	diff = frappe.utils.date_diff(to_date, from_date) or 1
	prev_from_date = frappe.utils.add_days(from_date, -diff)
	to_date_plus_one = frappe.utils.add_days(to_date, 1)

	Organization = DocType("CRM Organization")

	current_cond = (Organization.creation >= from_date) & (Organization.creation < to_date_plus_one)
	prev_cond = (Organization.creation >= prev_from_date) & (Organization.creation < from_date)
	if user:
		current_cond = current_cond & (Organization.responsavel == user)
		prev_cond = prev_cond & (Organization.responsavel == user)

	value, delta = _period_counts(current_cond, prev_cond, Organization)

	return {
		"title": _("Leads novos"),
		"tooltip": _("Empresas criadas no período"),
		"value": value,
		"delta": delta,
		"deltaSuffix": "%",
	}


def get_researched_companies(
	from_date: str | None = None, to_date: str | None = None, user: str | None = None
):
	"""Empresas pesquisadas: empresas ja triadas (fora do Inbox) criadas no periodo."""
	diff = frappe.utils.date_diff(to_date, from_date) or 1
	prev_from_date = frappe.utils.add_days(from_date, -diff)
	to_date_plus_one = frappe.utils.add_days(to_date, 1)

	Organization = DocType("CRM Organization")

	current_cond = (
		(Organization.creation >= from_date)
		& (Organization.creation < to_date_plus_one)
		& (Organization.in_inbox == 0)
	)
	prev_cond = (
		(Organization.creation >= prev_from_date)
		& (Organization.creation < from_date)
		& (Organization.in_inbox == 0)
	)
	if user:
		current_cond = current_cond & (Organization.responsavel == user)
		prev_cond = prev_cond & (Organization.responsavel == user)

	value, delta = _period_counts(current_cond, prev_cond, Organization)

	return {
		"title": _("Empresas pesquisadas"),
		"tooltip": _("Empresas já triadas (fora do Inbox)"),
		"value": value,
		"delta": delta,
		"deltaSuffix": "%",
	}


def get_followups_today(from_date: str | None = None, to_date: str | None = None, user: str | None = None):
	"""Follow-ups hoje: proximo follow-up marcado para hoje."""
	Organization = DocType("CRM Organization")
	today = frappe.utils.nowdate()

	query = frappe.qb.from_(Organization).select(Count("*").as_("count")).where(
		Organization.next_follow_up_date == today
	)
	if user:
		query = query.where(Organization.responsavel == user)

	result = query.run(as_dict=True)

	return {
		"title": _("Follow-ups hoje"),
		"tooltip": _("Empresas com follow-up marcado para hoje"),
		"value": result[0].count if result else 0,
	}


def get_followups_overdue(from_date: str | None = None, to_date: str | None = None, user: str | None = None):
	"""Follow-ups atrasados: proximo follow-up no passado, ainda em aberto."""
	Organization = DocType("CRM Organization")
	Status = DocType("CRM Deal Status")
	today = frappe.utils.nowdate()

	query = (
		frappe.qb.from_(Organization)
		.join(Status)
		.on(Organization.status == Status.name)
		.select(Count("*").as_("count"))
		.where((Organization.next_follow_up_date < today) & (Status.type.notin(["Won", "Lost"])))
	)
	if user:
		query = query.where(Organization.responsavel == user)

	result = query.run(as_dict=True)

	return {
		"title": _("Follow-ups atrasados"),
		"tooltip": _("Empresas com follow-up vencido, ainda em aberto"),
		"value": result[0].count if result else 0,
		"negativeIsBetter": True,
	}


def _communication_count(sent_or_received, from_date, to_date, user):
	diff = frappe.utils.date_diff(to_date, from_date) or 1
	prev_from_date = frappe.utils.add_days(from_date, -diff)
	to_date_plus_one = frappe.utils.add_days(to_date, 1)

	Communication = DocType("Communication")
	Organization = DocType("CRM Organization")

	base = (
		frappe.qb.from_(Communication)
		.join(Organization)
		.on(Communication.reference_name == Organization.name)
		.where(
			(Communication.reference_doctype == "CRM Organization")
			& (Communication.communication_type == "Communication")
			& (Communication.sent_or_received == sent_or_received)
		)
	)
	if user:
		base = base.where(Organization.responsavel == user)

	current_cond = (Communication.creation >= from_date) & (Communication.creation < to_date_plus_one)
	prev_cond = (Communication.creation >= prev_from_date) & (Communication.creation < from_date)

	query = base.select(
		Count(Case().when(current_cond, Communication.name).else_(None)).as_("current_count"),
		Count(Case().when(prev_cond, Communication.name).else_(None)).as_("prev_count"),
	)
	result = query.run(as_dict=True)
	current_count = result[0].current_count or 0
	prev_count = result[0].prev_count or 0
	delta = (current_count - prev_count) / prev_count * 100 if prev_count else 0
	return current_count, delta


def get_emails_sent(from_date: str | None = None, to_date: str | None = None, user: str | None = None):
	value, delta = _communication_count("Sent", from_date, to_date, user)
	return {
		"title": _("Emails enviados"),
		"tooltip": _("Emails enviados para empresas no período"),
		"value": value,
		"delta": delta,
		"deltaSuffix": "%",
	}


def get_emails_received(from_date: str | None = None, to_date: str | None = None, user: str | None = None):
	value, delta = _communication_count("Received", from_date, to_date, user)
	return {
		"title": _("Respostas recebidas"),
		"tooltip": _("Respostas de email recebidas no período"),
		"value": value,
		"delta": delta,
		"deltaSuffix": "%",
	}


def get_meetings_scheduled(from_date: str | None = None, to_date: str | None = None, user: str | None = None):
	"""Reunioes marcadas: transicoes de status para 'Reuniao Marcada' no periodo."""
	diff = frappe.utils.date_diff(to_date, from_date) or 1
	prev_from_date = frappe.utils.add_days(from_date, -diff)
	to_date_plus_one = frappe.utils.add_days(to_date, 1)

	StatusChangeLog = DocType("CRM Status Change Log")
	Organization = DocType("CRM Organization")

	base = (
		frappe.qb.from_(StatusChangeLog)
		.join(Organization)
		.on(StatusChangeLog.parent == Organization.name)
		.where((StatusChangeLog.parenttype == "CRM Organization") & (StatusChangeLog.to == "📅 Reunião Marcada"))
	)
	if user:
		base = base.where(Organization.responsavel == user)

	current_cond = (StatusChangeLog.to_date >= from_date) & (StatusChangeLog.to_date < to_date_plus_one)
	prev_cond = (StatusChangeLog.to_date >= prev_from_date) & (StatusChangeLog.to_date < from_date)

	query = base.select(
		Count(Case().when(current_cond, StatusChangeLog.name).else_(None)).as_("current_count"),
		Count(Case().when(prev_cond, StatusChangeLog.name).else_(None)).as_("prev_count"),
	)
	result = query.run(as_dict=True)
	current_count = result[0].current_count or 0
	prev_count = result[0].prev_count or 0
	delta = (current_count - prev_count) / prev_count * 100 if prev_count else 0

	return {
		"title": _("Reuniões marcadas"),
		"tooltip": _("Empresas que entraram em 'Reunião Marcada' no período"),
		"value": current_count,
		"delta": delta,
		"deltaSuffix": "%",
	}


def get_conversion(from_date: str | None = None, to_date: str | None = None, user: str | None = None):
	"""Conversao: % de empresas criadas no periodo que viraram Cliente."""
	to_date_plus_one = frappe.utils.add_days(to_date, 1)

	Organization = DocType("CRM Organization")

	base_cond = (Organization.creation >= from_date) & (Organization.creation < to_date_plus_one)
	won_cond = base_cond & (Organization.status == "🎉 Cliente")
	if user:
		base_cond = base_cond & (Organization.responsavel == user)
		won_cond = won_cond & (Organization.responsavel == user)

	query = frappe.qb.from_(Organization).select(
		Count(Case().when(base_cond, Organization.name).else_(None)).as_("total"),
		Count(Case().when(won_cond, Organization.name).else_(None)).as_("won"),
	)
	result = query.run(as_dict=True)
	total = result[0].total or 0
	won = result[0].won or 0
	conversion = (won / total * 100) if total else 0

	return {
		"title": _("Conversão"),
		"tooltip": _("% de empresas do período que viraram Cliente"),
		"value": conversion,
		"suffix": "%",
	}
