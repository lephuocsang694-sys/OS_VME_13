# FIFO and Python integration

Branch `sang-fifo` · PR #13 · Issues #10, #11, #12

Sang maintains FIFO, input validation, the simulator entry points and the shared test suite.
The integration branch includes unchanged Python policies from Huy (LRU, #16),
Dũng (OPT, #15) and Tài (Second-Chance, #14).

## Reproduce the checks

Run from the repository root with Python 3.10 or later.

```sh
python -m unittest -v
python main.py --cli
python main.py --cli --frames 3 --pages "1 2 3 4 1 2 5 1 2 3 4 5"
python main.py --cli --frames 4 --pages "1 2 3 4 1 2 5 1 2 3 4 5"
```

- Reject invalid page strings, negative pages and frame counts outside 1–50.
- A FIFO hit leaves the frame order and the next eviction unchanged.
- For the default input, FIFO, LRU, OPT and Second-Chance should produce 10, 9, 7 and 9 faults respectively.
- For the last two commands, FIFO should produce 9 faults with three frames and 10 with four. This demonstrates Belady’s anomaly.

Use `python main.py` with Tkinter for the desktop view. Run the tests and obtain a teammate review before merging.
