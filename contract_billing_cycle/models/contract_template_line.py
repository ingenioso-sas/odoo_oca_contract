# Copyright 2026 PayOnline Ing
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).

from odoo import api, fields, models


class ContractTemplateLine(models.Model):
    _inherit = "contract.template.line"

    recurrence_label = fields.Char(
        string="Recurrencia",
        compute="_compute_recurrence_label",
    )

    @api.depends(
        "recurring_interval",
        "recurring_rule_type",
        "recurring_invoicing_type",
        "display_type",
    )
    def _compute_recurrence_label(self):
        singular = {
            "daily": "día",
            "weekly": "semana",
            "monthly": "mes",
            "monthlylastday": "mes al último día",
            "quarterly": "trimestre",
            "semesterly": "semestre",
            "yearly": "año",
        }
        plural = {
            "daily": "días",
            "weekly": "semanas",
            "monthly": "meses",
            "monthlylastday": "meses al último día",
            "quarterly": "trimestres",
            "semesterly": "semestres",
            "yearly": "años",
        }
        invoicing = {
            "pre-paid": "Prepago",
            "post-paid": "Pospago",
        }
        for line in self:
            if line.display_type:
                line.recurrence_label = False
                continue
            interval = line.recurring_interval or 1
            labels = singular if interval == 1 else plural
            rule = labels.get(
                line.recurring_rule_type, line.recurring_rule_type or ""
            )
            invoicing_label = invoicing.get(
                line.recurring_invoicing_type,
                line.recurring_invoicing_type or "",
            )
            label = f"Cada {interval} {rule}"
            if invoicing_label:
                label = f"{label} · {invoicing_label}"
            line.recurrence_label = label
