from odoo import Command
from odoo.tests import TransactionCase


class TestStockRule(TransactionCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.warehouse = cls.env["stock.warehouse"].create(
            {
                "name": "Stock UX portal route test",
                "code": "SUPRT",
            }
        )
        cls.product = cls.env["product.product"].create(
            {
                "name": "Stock UX portal route product",
                "is_storable": True,
            }
        )
        cls.portal_user = cls.env["res.users"].create(
            {
                "name": "Stock UX portal route user",
                "login": "stock_ux_portal_route_user",
                "group_ids": [Command.set([cls.env.ref("base.group_portal").id])],
                "company_id": cls.env.company.id,
                "company_ids": [Command.set(cls.env.company.ids)],
            }
        )

    def test_portal_orderpoint_does_not_create_bare_supplier_pull(self):
        values = {"warehouse_id": self.warehouse}
        internal_rule = self.env["stock.rule"]._get_rule(
            self.product,
            self.warehouse.lot_stock_id,
            values,
        )
        portal_rule = (
            self.env["stock.rule"]
            .with_user(self.portal_user)
            .sudo()
            .with_context(from_orderpoint=True)
            ._get_rule(
                self.product,
                self.warehouse.lot_stock_id,
                values,
            )
        )

        self.assertEqual(internal_rule.action, "pull")
        self.assertEqual(internal_rule.location_src_id.usage, "supplier")
        self.assertFalse(portal_rule)
