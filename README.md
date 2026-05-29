# Amazon Warehouse Robot — A* Path Planning

A* search algorithm for an autonomous warehouse robot that picks up and deposits pallets in a 16×16 grid map. Models realistic operational constraints: directional pallet orientation, rotation cost, and sequential multi-order planning.

## What it does

The robot operates in a discrete grid where each cell can be free, an obstacle, a pallet pickup point, or a deposit zone. Planning accounts for:

- **Rotation cost**: turning costs more than moving straight (cardinal direction as part of state).
- **Pallet orientation constraints**: pallets are aligned either NS or WE; the robot must approach from the correct axis.
- **Lift / lower actions**: picking up and depositing pallets are explicit state transitions.
- **Multi-order planning**: the algorithm chains A* calls to fulfill a sequence of pickup→deposit orders.
- **Action plan output**: converts the path into a sequence of robot commands (`move(1)`, `rotateRight`, `rotateLeft`, `upLift`, `downLift`) compatible with a Gazebo simulation interface.
- **Statistics**: reports total cost, nodes expanded, and execution time.

## Project structure

```
05_amazon_warehouse_astar/
├── warehouse_astar.py   # Complete implementation: Node class, A*, action plan, map parser
└── requirements.txt
```

No external dependencies beyond the Python standard library.

## Quick start

```bash
python warehouse_astar.py <map_file> <orders_file>
```

Example:
```bash
python warehouse_astar.py map.txt orders.txt
```

### Map file format

A 16×16 grid where each cell is one of:
- `0` — free cell
- `1` — obstacle
- `P` — pallet (with orientation tag)
- `D` — deposit zone

### Orders file format

One order per line: `pickup_id deposit_id`

## Algorithm details

State: `(row, col, facing_direction, pallet_held)`

Heuristic: Manhattan distance to next target, weighted by minimum rotation cost.

The planner iterates through all orders sequentially, using the final state of one A* call as the initial state of the next — simulating a real warehouse robot that carries out orders one at a time.

## No external dependencies

This project uses only the Python standard library (`sys`, `datetime`, `heapq`). No `pip install` required — run directly with any Python 3.8+ interpreter.
