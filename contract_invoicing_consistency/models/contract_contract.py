# Copyright 2026 PayOnline Ing
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).

from odoo import _, api, fields, models
from odoo.exceptions import ValidationError


class ContractContract(models.Model):
    _inherit = "contract.contract"

    mixed_invoicing_warning = fields.Text(
        string="Invoicing Type Warning",
        compute="_compute_mixed_invoicing_warning",
    )

    @api.depends(
        "contract_line_ids.recurring_invoicing_type",
        "contract_line_ids.display_type",
        "contract_line_ids.is_recurring_note",
    )
    def _compute_mixed_invoicing_warning(self):
        for contract in self:
            lines = contract.contract_line_ids.filtered(
                lambda line: (not line.display_type or line.is_recurring_note)
                and not getattr(line, "is_canceled", False)
            )
            pre_paid = lines.filtered(
                lambda line: line.recurring_invoicing_type == "pre-paid"
            )
            post_paid = lines.filtered(
                lambda line: line.recurring_invoicing_type != "pre-paid"
            )
            if not pre_paid or not post_paid:
                contract.mixed_invoicing_warning = False
                continue
            empty_type = lines.filtered(
                lambda line: not line.recurring_invoicing_type
            )
            warning = _(
                "Este contrato mezcla líneas Prepago y Pospago. "
                "Prepago: %(pre)s. Pospago: %(post)s. "
                "Se facturarán en fechas distintas; si desea una sola "
                "factura por período, unifique el tipo de facturación.",
                pre=self._mixed_invoicing_line_names(pre_paid),
                post=self._mixed_invoicing_line_names(post_paid),
            )
            if empty_type:
                warning = " ".join(
                    [
                        warning,
                        _(
                            "Líneas sin tipo configurado (se comportan como "
                            "Pospago): %(lines)s.",
                            lines=self._mixed_invoicing_line_names(empty_type),
                        ),
                    ]
                )
            contract.mixed_invoicing_warning = warning

    @api.constrains("contract_line_ids", "invoicing_mode")
    def _check_mixed_invoicing_block(self):
        """P1-3 (bloqueo duro): mezcla bloqueada con ancla/skip/validate_send.

        Solo se bloquea cuando la mezcla va acompañada de ancla distinta
        de 1, omisión en cero o envío automático. El aviso informativo
        sigue en _compute_mixed_invoicing_warning.
        """
        for contract in self:
            lines = contract.contract_line_ids.filtered(
                lambda line: (not line.display_type or line.is_recurring_note)
                and not getattr(line, "is_canceled", False)
            )
            pre_paid = lines.filtered(
                lambda line: line.recurring_invoicing_type == "pre-paid"
            )
            post_paid = lines.filtered(
                lambda line: line.recurring_invoicing_type == "post-paid"
                or not line.recurring_invoicing_type
            )
            if not pre_paid or not post_paid:
                continue
            anchor = getattr(contract, "billing_anchor_day", 1) or 1
            skip_zero = bool(getattr(contract, "skip_zero_invoices", False))
            validate_send = (
                getattr(contract, "invoicing_mode", False) == "validate_send"
            )
            if anchor != 1 or skip_zero or validate_send:
                raise ValidationError(
                    self.env._(
                        "El contrato mezcla Prepago y Pospago y usa día de "
                        "facturación (%(anchor)s), omisión en cero o envío "
                        "automático. Unifique el tipo de facturación.",
                        anchor=anchor,
                    )
                )

    @api.model
    def _mixed_invoicing_line_names(self, lines):
        return ", ".join(line.name or line.display_name for line in lines) or _(
            "ninguna"
        )
