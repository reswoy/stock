##############################################################################
# For copyright and license notices, see __manifest__.py file in module root
# directory
##############################################################################
from odoo import api, fields, models


class StockRule(models.Model):
    _inherit = "stock.rule"

    propagate_carrier = fields.Boolean(compute="_compute_propagate_carrier", store=True, readonly=False)

    @api.depends("picking_type_id.code")
    def _compute_propagate_carrier(self):
        """Make True by default if picking code is outgoing"""
        for rec in self:
            rec.propagate_carrier = rec.picking_type_id.code == "outgoing"

    @api.model
    def _get_rule(self, product_id, location_id, values):
        rule = super()._get_rule(product_id, location_id, values)

        # An orderpoint can be evaluated inside a portal transaction while
        # running in sudo mode (for example, during an eCommerce checkout).
        # A bare pull rule from a supplier location would silently fabricate an
        # incoming transfer without a purchase document.  Treat that route as
        # unavailable for external users so Odoo records the standard
        # procurement-exception activity instead.  Internal schedulers and
        # configured Buy routes keep their standard behavior.
        if (
            self.env.context.get("from_orderpoint")
            and self.env.user.share
            and rule.action == "pull"
            and rule.location_src_id.usage == "supplier"
        ):
            return self.browse()
        return rule
