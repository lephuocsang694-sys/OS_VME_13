"""Shared data models for OS_VME_13 (Python 3.7+, standard library only).

Run python models.py to print example inputs and results as JSON.
The wire format matches simulate(pages, count, policy) in simulator.js.
Slots and clock pointers are zero-based. None means empty, never page 0.
"""
from dataclasses import asdict, dataclass
from typing import Optional, Tuple
import json
import re

POLICIES = ("FIFO", "LRU", "OPT", "Second-Chance")
MAX_PAGE = 2**53 - 1  # Number.MAX_SAFE_INTEGER in JavaScript


def _integer(value, low, high, name):
    if type(value) is not int or not low <= value <= high:
        raise ValueError(f"{name} must be an integer in [{low}, {high}]")


@dataclass(frozen=True)
class SimulationInput:
    pages: Tuple[int, ...]
    count: int
    policy: str

    def __post_init__(self):
        object.__setattr__(self, "pages", tuple(self.pages))
        _integer(self.count, 1, 50, "count")
        if self.policy not in POLICIES:
            raise ValueError(f"Unknown policy: {self.policy}")
        if not 1 <= len(self.pages) <= 500:
            raise ValueError("Expected 1 to 500 references")
        for page in self.pages:
            _integer(page, 0, MAX_PAGE, "page")

    @classmethod
    def parse(cls, raw: str, count: int, policy: str):
        if not re.fullmatch(r"[0-9]+(?:(?:\s*,\s*|\s+)[0-9]+)*", raw.strip()):
            raise ValueError("Separate nonnegative page numbers with commas or spaces")
        return cls(tuple(map(int, re.split(r"[\s,]+", raw.strip()))), count, policy)

    def to_dict(self):
        return dict(pages=list(self.pages), count=self.count, policy=self.policy)


@dataclass(frozen=True)
class ClockState:
    bits: Tuple[int, ...]
    pointer: int

    def __post_init__(self):
        object.__setattr__(self, "bits", tuple(self.bits))
        _integer(len(self.bits), 1, 50, "bit count")
        _integer(self.pointer, 0, len(self.bits) - 1, "pointer")
        for bit in self.bits:
            _integer(bit, 0, 1, "reference bit")


@dataclass(frozen=True)
class Step:
    """Frame contents immediately after one access. A miss is a fault."""
    page: int
    frames: Tuple[Optional[int], ...]
    hit: bool
    victim: Optional[int]
    slot: int
    clock: Optional[ClockState] = None

    def __post_init__(self):
        object.__setattr__(self, "frames", tuple(self.frames))
        _integer(len(self.frames), 1, 50, "frame count")
        _integer(self.slot, 0, len(self.frames) - 1, "slot")
        _integer(self.page, 0, MAX_PAGE, "page")
        for frame in self.frames:
            if frame is not None:
                _integer(frame, 0, MAX_PAGE, "frame page")
        if type(self.hit) is not bool or self.frames[self.slot] != self.page:
            raise ValueError("Invalid hit flag or page at slot")
        if self.victim is not None:
            _integer(self.victim, 0, MAX_PAGE, "victim")
            if self.hit or self.victim in self.frames:
                raise ValueError("Invalid victim")
        if self.clock is not None and len(self.clock.bits) != len(self.frames):
            raise ValueError("Expected one reference bit per frame")

    @classmethod
    def from_dict(cls, data):
        clock = data.get("clock")
        return cls(**{**data, "clock": None if clock is None else ClockState(**clock)})

    def to_dict(self):
        data = asdict(self)
        data["frames"] = list(self.frames)
        if self.clock is not None:
            data["clock"]["bits"] = list(self.clock.bits)
        return data


@dataclass(frozen=True)
class SimulationResult:
    """Validate the trace against its input and derive all statistics."""
    request: SimulationInput
    steps: Tuple[Step, ...]

    def __post_init__(self):
        object.__setattr__(self, "steps", tuple(self.steps))
        if len(self.steps) != len(self.request.pages):
            raise ValueError("Expected one step per reference")
        frames = [None] * self.request.count
        for i, (page, step) in enumerate(zip(self.request.pages, self.steps), 1):
            if step.page != page or step.hit != (page in frames):
                raise ValueError(f"Step {i}: incorrect page or hit")
            if (step.clock is not None) != (self.request.policy == "Second-Chance"):
                raise ValueError(f"Step {i}: clock required only for Second-Chance")
            if step.hit:
                slot = frames.index(page)
            else:
                slot = frames.index(None) if None in frames else step.slot
            if slot >= len(frames) or slot != step.slot:
                raise ValueError(f"Step {i}: invalid frame index")
            if not step.hit and step.victim != frames[slot]:
                raise ValueError(f"Step {i}: incorrect victim")
            frames[slot] = page
            if tuple(frames) != step.frames:
                raise ValueError(f"Step {i}: inconsistent frame snapshot")

    @property
    def hits(self):
        return sum(step.hit for step in self.steps)

    @property
    def faults(self):
        return len(self.steps) - self.hits

    def to_dict(self):
        n = len(self.steps)
        return dict(policy=self.request.policy, steps=[s.to_dict() for s in self.steps],
                    hits=self.hits, faults=self.faults, hitRate=100*self.hits/n,
                    faultRate=100*self.faults/n)


# Checkpoint 01: common input and expected fault counts, not a policy engine.
PAGES = (7, 0, 1, 2, 0, 3, 0, 4, 2, 3, 0, 3, 2)
SAMPLE_INPUTS = {name: SimulationInput(PAGES, 3, name) for name in POLICIES}
EXPECTED_FAULTS = {"FIFO": 10, "LRU": 9, "OPT": 7, "Second-Chance": 9}

# Recorded frame indices for the sample only. The other fields are derived.
_SLOTS = {
    "FIFO": (0, 1, 2, 0, 1, 1, 2, 0, 1, 2, 0, 2, 1),
    "LRU": (0, 1, 2, 0, 1, 2, 1, 0, 2, 1, 0, 1, 2),
    "OPT": (0, 1, 2, 0, 1, 2, 1, 1, 0, 2, 1, 2, 0),
    "Second-Chance": (0, 1, 2, 0, 1, 2, 1, 0, 1, 2, 2, 0, 1),
}
_CLOCKS = (
    ClockState((1, 0, 0), 1),
    ClockState((1, 1, 0), 2),
    ClockState((1, 1, 1), 0),
    ClockState((1, 0, 0), 1),
    ClockState((1, 1, 0), 1),
    ClockState((1, 0, 1), 0),
    ClockState((1, 1, 1), 0),
    ClockState((1, 0, 0), 1),
    ClockState((1, 1, 0), 2),
    ClockState((1, 1, 1), 2),
    ClockState((0, 0, 1), 0),
    ClockState((1, 0, 1), 1),
    ClockState((1, 1, 1), 1),
)


def sample_result(policy: str) -> SimulationResult:
    """Return the recorded example for one of the four policies."""
    request = SAMPLE_INPUTS[policy]
    frames = [None] * request.count
    steps = []
    for i, page in enumerate(request.pages):
        slot = _SLOTS[policy][i]
        hit = page in frames
        victim = None if hit else frames[slot]
        frames[slot] = page
        clock = _CLOCKS[i] if policy == "Second-Chance" else None
        steps.append(Step(page, tuple(frames), hit, victim, slot, clock))
    return SimulationResult(request, tuple(steps))


if __name__ == "__main__":
    examples = [{"input": SAMPLE_INPUTS[p].to_dict(), "result": sample_result(p).to_dict()}
                for p in POLICIES]
    print(json.dumps(examples, indent=2))
