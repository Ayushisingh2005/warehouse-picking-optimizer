import itertools
import tempfile
import unittest
from pathlib import Path

from optimizer import Pick, Product, distance, load_inventory, load_orders, plan_picks

DATA = Path(__file__).resolve().parent / 'data'


class OptimizerTests(unittest.TestCase):
    def test_demo_loads(self):
        inventory = load_inventory(DATA / 'demo_inventory.csv')
        orders = load_orders(DATA / 'demo_orders.csv', inventory)
        self.assertEqual(len(inventory), 10)
        self.assertEqual(sum(map(len, orders.values())), 20)

    def test_duplicate_skus_are_combined(self):
        product = Product('A', 'Pen', 5)
        self.assertEqual(plan_picks([Pick(product, 2), Pick(product, 3)]), [Pick(product, 5)])

    def test_route_matches_brute_force(self):
        positions = [1, 3, 8, 12, 15]
        picks = [Pick(Product(str(i), str(i), p), 1) for i, p in enumerate(positions)]
        for start, finish in [(0, 0), (5, 10), (20, 0), (8, 3), (2, 18)]:
            plan = plan_picks(picks, start, finish)
            actual = distance([p.product.position for p in plan], start, finish)
            expected = min(distance(route, start, finish) for route in itertools.permutations(positions))
            self.assertEqual(actual, expected)

    def test_invalid_inventory(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / 'inventory.csv'
            for value in ['NaN', 'inf', '-1']:
                path.write_text(f'sku,name,position_m\nA,Pen,{value}\n', encoding='utf-8')
                with self.assertRaises(ValueError):
                    load_inventory(path)
            path.write_text('sku,name,position_m\nA,Pen,1\nA,Pencil,2\n', encoding='utf-8')
            with self.assertRaisesRegex(ValueError, 'duplicate SKU'):
                load_inventory(path)

    def test_invalid_orders(self):
        inventory = {'A': Product('A', 'Pen', 1)}
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / 'orders.csv'
            for line in ['O1,B,2', 'O1,A,0', 'O1,A,-1', 'O1,A,1.5']:
                path.write_text('order_id,sku,quantity\n' + line + '\n', encoding='utf-8')
                with self.assertRaises(ValueError):
                    load_orders(path, inventory)

    def test_planned_route_never_longer_for_demo(self):
        inventory = load_inventory(DATA / 'demo_inventory.csv')
        for picks in load_orders(DATA / 'demo_orders.csv', inventory).values():
            planned = plan_picks(picks)
            before = distance([p.product.position for p in picks], 0, 0)
            after = distance([p.product.position for p in planned], 0, 0)
            self.assertLessEqual(after, before)


if __name__ == '__main__':
    unittest.main()
