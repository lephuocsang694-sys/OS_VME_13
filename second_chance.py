from models import ClockState


class SecondChance:
    def __init__(self, count):
        self.bits = [0] * count
        self.pointer = 0

    def choose(self, frames, pages, index):
        while self.bits[self.pointer]:
            self.bits[self.pointer] = 0
            self.pointer = (self.pointer + 1) % len(self.bits)
        return self.pointer

    def touch(self, slot, hit, index):
        self.bits[slot] = 1
        if not hit:
            self.pointer = (slot + 1) % len(self.bits)
        return ClockState(tuple(self.bits), self.pointer)
