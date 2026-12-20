# OS_VME_13 — Page Replacement Simulator

This project compares four page replacement algorithms using the same page reference string. Each step shows the contents of every frame, whether the access was a hit or a fault, and which page was evicted, if any.

## Team assignments

| Member | Branch | Algorithm | Assigned files | Issues |
|---|---|---|---|---|
| Sang | sang-fifo | FIFO | `fifo.py`, `main.py` | [#10](https://github.com/lephuocsang694-sys/OS_VME_13/issues/10), [#11](https://github.com/lephuocsang694-sys/OS_VME_13/issues/11), [#12](https://github.com/lephuocsang694-sys/OS_VME_13/issues/12) |
| Huy | huy-lru | LRU | `lru.py` | [#1](https://github.com/lephuocsang694-sys/OS_VME_13/issues/1), [#2](https://github.com/lephuocsang694-sys/OS_VME_13/issues/2), [#3](https://github.com/lephuocsang694-sys/OS_VME_13/issues/3) |
| Dũng | dung-opt | OPT | `opt.py` | [#4](https://github.com/lephuocsang694-sys/OS_VME_13/issues/4), [#5](https://github.com/lephuocsang694-sys/OS_VME_13/issues/5), [#6](https://github.com/lephuocsang694-sys/OS_VME_13/issues/6) |
| Tài | tai-second-chance | Second-Chance | `second_chance.py` | [#7](https://github.com/lephuocsang694-sys/OS_VME_13/issues/7), [#8](https://github.com/lephuocsang694-sys/OS_VME_13/issues/8), [#9](https://github.com/lephuocsang694-sys/OS_VME_13/issues/9) |

Each member uses their own GitHub account to commit changes to their assigned branch.

### Shared Python files

All four members review the shared files on [sang-fifo](https://github.com/lephuocsang694-sys/OS_VME_13/tree/sang-fifo).

- `models.py` defines simulation inputs, frame snapshots and results.
- `simulator.py` runs the four policies and records each access.
- `test_simulator.py` checks policy behavior and expected results.

## Development workflow

1. Run `git fetch origin`, then switch to your assigned branch. For example, Huy runs `git switch huy-lru`.
2. Stage only the files you worked on with `git add <file>`. Review the staged changes with `git diff --cached`.
3. Include the relevant issue number in your commit message and push to your branch. New commits automatically appear in the open pull request for that branch.
4. Add test results to the pull request targeting `main`. Ask a teammate to review the changes before merging. Keep your branch for future work.

## Shared test case

Start with three empty frames and use this page reference string:

`7 0 1 2 0 3 0 4 2 3 0 3 2`

| Algorithm | Expected page faults | Expected page hits |
|---|---:|---:|
| FIFO | 10 | 3 |
| LRU | 9 | 4 |
| OPT | 7 | 6 |
| Second-Chance | 9 | 4 |

Leave the victim page field blank on a hit or when loading a page into an empty frame. Each algorithm should record 13 accesses in total.
