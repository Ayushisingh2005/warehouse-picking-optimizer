# Warehouse Order Picking Optimizer

## Problem

Warehouse workers may walk repeatedly between shelves when collecting products.
This can increase the distance travelled during order preparation.
The proposed tool groups products by shelf position.
It generates a picking sequence and estimates walking distance.
The goal is to reduce unnecessary walking for the picker.

## Target User

A warehouse or wholesale shop picker.

Demo scenario — Ravi, a fictional stationery wholesaler picker.
The actual business and beneficiary will be confirmed through fieldwork.

## Existing Approaches

1. Paper pick lists can require repeated trips between shelves.
2. Experienced workers may choose routes from memory, which can be difficult for new staff.

## Sources

### Google OR-Tools
https://developers.google.com/optimization/routing/tsp

The example models routes using a distance matrix.
It explains how to represent travel between stops.
The prototype will begin with a simpler single-aisle model.

### Python CSV Documentation
https://docs.python.org/3/library/csv.html

The CSV module supports reading tabular data.
DictReader maps column names to values.
The project will use it to read inventory and order records.

## Scope

- Read inventory and order CSV files.
- Generate a single-aisle picking sequence.
- Compare original and planned walking distances.
- Validate invalid input.