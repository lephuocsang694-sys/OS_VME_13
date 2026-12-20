from fifo import FIFO
from lru import LRU
from opt import OPT
from second_chance import SecondChance
from models import POLICIES, SimulationInput, SimulationResult, Step

ENGINES = {"FIFO": FIFO, "LRU": LRU, "OPT": OPT, "Second-Chance": SecondChance}


def simulate(request: SimulationInput) -> SimulationResult:
    engine = ENGINES[request.policy](request.count)
    frames = [None] * request.count
    steps = []
    for index, page in enumerate(request.pages):
        hit = page in frames
        victim = None
        if hit:
            slot = frames.index(page)
        else:
            if None in frames:
                slot = frames.index(None)
            else:
                slot = engine.choose(frames, request.pages, index)
                victim = frames[slot]
            frames[slot] = page
        clock = engine.touch(slot, hit, index)
        steps.append(Step(page, tuple(frames), hit, victim, slot, clock))
    return SimulationResult(request, tuple(steps))


def compare(raw, count):
    return {p: simulate(SimulationInput.parse(raw, count, p)) for p in POLICIES}
