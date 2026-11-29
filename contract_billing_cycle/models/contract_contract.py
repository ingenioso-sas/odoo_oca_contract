# Copyright 2026 PayOnline Ing
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).

from odoo import api, fields, models
from odoo.exceptions import ValidationError


class ContractContract(models.Model):
    _inherit = "contract.contract"

    line_recurrence_warning = fields.Text(
        string="Line Recurrence Warning",
        compute="_compute_line_recurrence_warning",
    )

    @api.depends(
        "line_recurrence",
        "recurring_rule_type",
        "recurring_interval",
        "contract_line_ids.recurring_rule_type",
        "contract_line_ids.recurring_interval",
        "contract_line_ids.display_type",
    )
    def _compute_line_recurrence_warning(self):
        for contract in self:
            if not contract.line_recurrence:
                contract.line_recurrence_warning = False
                continue
            mismatched = contract.contract_line_ids.filtered(
                lambda line: not line.display_type
                and not getattr(line, "is_canceled", False)
                and (
                    line.recurring_rule_type != contract.recurring_rule_type
                    or line.recurring_interval
                    != contract.recurring_interval
                )
            )
            if not mismatched:
                contract.line_recurrence_warning = False
                continue
            contract.line_recurrence_warning = self.env._(
                "La recurrencia de la cabecera del contrato no coincide con "
                "la de las líneas: %(lines)s. La cabecera no actualiza las "
                "líneas existentes. Edite la recurrencia en cada línea o "
                "desactive 'Recurrencia por línea' para que hereden la "
                "cabecera.",
                lines=", ".join(mismatched.mapped("name")),
            )

    def write(self, vals):
        res = super().write(vals)
        if any(
            key in vals
            for key in (
                "billing_anchor_day",
                "free_trial_duration",
                "free_trial_unit",
                "free_trial_discount",
            )
        ):
            self.contract_line_ids._sync_free_trial_discount()
        return res

    def _prepare_recurring_invoices_values(self, date_ref=False):
        """Build invoice values and optionally drop zero-total invoices.

        P0-4 (bloqueo duro): no se permite omitir facturas en cero si el
        contrato usa beneficios con conteo (max_invoices/max_months) o
        referidos activos, porque las fechas avanzarían sin consumir el
        beneficio ni generar documento.
        """
        invoices_values = []
        for contract in self:
            values = super(
                ContractContract, contract
            )._prepare_recurring_invoices_values(date_ref=date_ref)
            if contract.skip_zero_invoices:
                contract._check_skip_zero_compatible()
                filtered = [
                    vals
                    for vals in values
                    if not contract._is_zero_invoice_vals(vals)
                ]
                if len(filtered) < len(values):
                    contract.message_post(
                        body=self.env._(
                            "Factura(s) en cero omitida(s) según la "
                            "configuración del contrato."
                        )
                    )
                values = filtered
            invoices_values.extend(values)
        return invoices_values

    def _check_skip_zero_compatible(self):
        """Raise if skip_zero would corrupt counted benefits."""
        self.ensure_one()
        Discount = self.env["contract.invoice.discount"]
        # Contados: max_invoices limitado o vigencia con fecha fin.
        # Se excluye la prueba gratuita (is_free_trial): omitir ceros
        # durante el trial es el uso previsto del flag.
        discount_domain = [
            ("contract_id", "=", self.id),
            ("active", "=", True),
            "|",
            ("max_invoices", "!=", 0),
            ("date_end", "!=", False),
        ]
        if "is_free_trial" in Discount._fields:
            discount_domain = [
                ("contract_id", "=", self.id),
                ("active", "=", True),
                ("is_free_trial", "=", False),
                "|",
                ("max_invoices", "!=", 0),
                ("date_end", "!=", False),
            ]
        discount_rules = Discount.sudo().search(discount_domain, limit=1)
        if discount_rules:
            raise ValidationError(
                self.env._(
                    "No se puede omitir facturas en cero: el contrato usa "
                    "descuentos con límite (máximo de facturas o fecha fin). "
                    "Desactive 'Omitir facturas en cero' o quite el límite."
                )
            )
        Referral = self.env.get("contract.referral")
        if Referral is not None:
            referrals = Referral.sudo().search(
                [
                    ("referred_contract_id", "=", self.id),
                    ("state", "=", "active"),
                ],
                limit=1,
            )
            if referrals:
                raise ValidationError(
                    self.env._(
                        "No se puede omitir facturas en cero: el contrato "
                        "tiene un referido activo. Desactive la omisión."
                    )
                )

    @api.constrains("skip_zero_invoices", "billing_anchor_day")
    def _check_skip_zero_enabled(self):
        for contract in self.filtered("skip_zero_invoices"):
            contract._check_skip_zero_compatible()
        self._check_anchor_lines_compatible()

    def _check_anchor_lines_compatible(self):
        """Dispara el control ancla+fórmula al cambiar el ancla en cabecera.

        El constrains de línea (contract_id, qty_formula_id) no se dispara
        cuando solo cambia billing_anchor_day en el contrato, por eso se
        revalida aquí.
        """
        for contract in self:
            anchor = getattr(contract, "billing_anchor_day", 1) or 1
            if anchor == 1:
                continue
            bad_lines = contract.contract_line_ids.filtered(
                lambda line, anchor_day=anchor: getattr(
                    line, "qty_formula_id", False
                )
                and not line._uses_prorated_quantity_formula()
            )
            if bad_lines:
                raise ValidationError(
                    self.env._(
                        "El día de facturación (%(anchor)s) es incompatible "
                        "con fórmula de cantidad manual en: %(lines)s. Use "
                        "la fórmula prorrateada o vuelva el ancla a 1.",
                        anchor=anchor,
                        lines=", ".join(bad_lines.mapped("display_name")),
                    )
                )

    def _is_zero_invoice_vals(self, vals):
        currency = (
            self.env["res.currency"].browse(vals.get("currency_id"))
            or self.currency_id
        )
        total = 0.0
        for command in vals.get("invoice_line_ids", []):
            line_vals = (
                command[2]
                if isinstance(command, (list, tuple)) and len(command) == 3
                else {}
            )
            if not isinstance(line_vals, dict) or line_vals.get(
                "display_type"
            ) in ("line_section", "line_note"):
                continue
            price = line_vals.get("price_unit", 0.0) or 0.0
            quantity = line_vals.get("quantity", 0.0) or 0.0
            discount = line_vals.get("discount", 0.0) or 0.0
            total += price * quantity * (1.0 - discount / 100.0)
        return currency.is_zero(total)
