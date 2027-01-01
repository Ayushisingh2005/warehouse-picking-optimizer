# Warehouse Order Picking Optimizer

A Python command-line tool that plans picks along one straight aisle. It reads an inventory and order lines from CSV, consolidates repeated SKUs and compares walking distance with the original order-line sequence.

Watch the Demo-https://drive.google.com/file/d/1ZYbpNbVa22ZvvTZSyGhVbVrtHxAih7oa/view?usp=sharing

## Run in VS Code

Install Python 3.10 or later. Open this folder in VS Code and use **Terminal → New Terminal**.

```powershell
python optimizer.py
python optimizer.py --order DEMO-01 --output picklist.csv
python -m unittest -v
```

The default files in `data/` are **Real data**. The 20 order lines are for testing the software.

To use other files

```powershell
python optimizer.py --inventory my_inventory.csv --orders my_orders.csv --start 0 --finish 0 --output picklist.csv
```

## CSV formats

Inventory columns are `sku,name,position_m`. Each SKU must be unique. The position is a nonnegative distance in metres from the aisle origin.

Order columns are `order_id,sku,quantity`. Each SKU must exist in the inventory and quantity must be a positive integer. Rows within an order define the original pick sequence. Repeated SKUs are consolidated in the proposed checklist.

## Method

The tool compares a left-first and right-first traversal from the starting point. It picks stops encountered along each traversal and selects the shorter route to the finish point. In a single straight aisle with unrestricted travel, visiting either extreme first covers the possible optimal routes. The original and proposed distances include travel from start to finish.

## Limitations

The model assumes a single straight aisle, free movement in both directions and one location per SKU. It excludes congestion, picking time, cart capacity, stock availability and multiple aisles. Distance savings are estimates and do not establish time savings.

## Fieldwork and submission

See `research.md` for the proposed scope and `fieldwork.md` for the visit checklist. The assignment requires a real nearby person, at least 20 personally collected entries, timestamped photos and an independently written reflection.
