"""Plan picks in a single straight aisle using measured shelf positions."""
import argparse
import csv
import math
from collections import Counter
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class Product:
    sku: str
    name: str
    position: float


@dataclass(frozen=True)
class Pick:
    product: Product
    quantity: int


def read_rows(path, fields):
    with open(path, encoding='utf-8-sig', newline='') as file:
        reader = csv.DictReader(file)
        if reader.fieldnames != fields:
            raise ValueError(f'{path}: expected columns {",".join(fields)}')
        for line, row in enumerate(reader, 2):
            if None in row or any(value is None or not value.strip() for value in row.values()):
                raise ValueError(f'{path}, row {line}: missing or extra fields')
            yield line, {key: value.strip() for key, value in row.items()}


def position(value):
    number = float(value)
    if not math.isfinite(number) or number < 0:
        raise ValueError('position must be a finite nonnegative number')
    return number


def load_inventory(path):
    inventory = {}
    for line, row in read_rows(path, ['sku', 'name', 'position_m']):
        try:
            sku = row['sku']
            if sku in inventory:
                raise ValueError(f'duplicate SKU {sku}')
            inventory[sku] = Product(sku, row['name'], position(row['position_m']))
        except ValueError as exc:
            raise ValueError(f'{path}, row {line}: {exc}') from exc
    if not inventory:
        raise ValueError(f'{path}: no products')
    return inventory


def load_orders(path, inventory):
    orders = {}
    for line, row in read_rows(path, ['order_id', 'sku', 'quantity']):
        try:
            sku = row['sku']
            if sku not in inventory:
                raise ValueError(f'unknown SKU {sku}')
            quantity = int(row['quantity'])
            if quantity <= 0:
                raise ValueError('quantity must be a positive integer')
            orders.setdefault(row['order_id'], []).append(Pick(inventory[sku], quantity))
        except ValueError as exc:
            raise ValueError(f'{path}, row {line}: {exc}') from exc
    if not orders:
        raise ValueError(f'{path}: no order lines')
    return orders


def distance(stops, start, finish):
    points = [start, *stops, finish]
    return sum(abs(b - a) for a, b in zip(points, points[1:]))


def plan_picks(picks, start=0.0, finish=0.0):
    """Return an optimal 1-D route, consolidating repeated SKUs."""
    start, finish = position(start), position(finish)
    quantities = Counter()
    products = {}
    for pick in picks:
        quantities[pick.product.sku] += pick.quantity
        products[pick.product.sku] = pick.product
    positions = sorted({product.position for product in products.values()})
    # In one dimension an optimal route can visit either extreme first.
    # Pick stops along the way before reversing direction.
    left_first = sorted((p for p in positions if p <= start), reverse=True)
    left_first += [p for p in positions if p > start]
    right_first = [p for p in positions if p >= start]
    right_first += sorted((p for p in positions if p < start), reverse=True)
    route = min((left_first, right_first), key=lambda r: (distance(r, start, finish), r))
    rank = {p: i for i, p in enumerate(route)}
    skus = sorted(products, key=lambda sku: (rank[products[sku].position], sku))
    return [Pick(products[sku], quantities[sku]) for sku in skus]


def write_picks(path, plans):
    with open(path, 'w', encoding='utf-8', newline='') as file:
        writer = csv.writer(file)
        writer.writerow(['order_id', 'step', 'sku', 'name', 'position_m', 'quantity'])
        for order_id, picks in plans.items():
            for step, pick in enumerate(picks, 1):
                writer.writerow([order_id, step, pick.product.sku, pick.product.name,
                                 pick.product.position, pick.quantity])


def main():
    data = Path(__file__).resolve().parent / 'data'
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--inventory', type=Path, default=data / 'demo_inventory.csv')
    parser.add_argument('--orders', type=Path, default=data / 'demo_orders.csv')
    parser.add_argument('--order', help='Plan only this order ID')
    parser.add_argument('--start', default=0, help='Start position in metres')
    parser.add_argument('--finish', default=0, help='Finish position in metres')
    parser.add_argument('--output', type=Path, help='Write the picking checklist to a CSV file')
    args = parser.parse_args()
    try:
        start, finish = position(args.start), position(args.finish)
        inventory = load_inventory(args.inventory)
        orders = load_orders(args.orders, inventory)
        if args.order is not None:
            if args.order not in orders:
                raise ValueError(f'unknown order {args.order}')
            orders = {args.order: orders[args.order]}
        plans = {}
        for order_id, original in orders.items():
            plan = plan_picks(original, start, finish)
            plans[order_id] = plan
            before = distance([p.product.position for p in original], start, finish)
            after = distance([p.product.position for p in plan], start, finish)
            print(f'Order {order_id}: {before:.1f} m original, {after:.1f} m planned, '
                  f'{before - after:.1f} m saved')
            for step, pick in enumerate(plan, 1):
                p = pick.product
                print(f'  {step}. {p.sku} {p.name} at {p.position:g} m, qty {pick.quantity}')
        if args.output:
            write_picks(args.output, plans)
            print(f'Checklist saved to {args.output}')
    except (OSError, ValueError, csv.Error) as exc:
        parser.exit(2, f'Error: {exc}\n')


if __name__ == '__main__':
    main()
