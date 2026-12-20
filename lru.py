class LRU:
    def __init__(self, count):
        self.last_access = [-1] * count

    def choose(self, frames, pages, index):
        return self.last_access.index(min(self.last_access))

    def touch(self, slot, hit, index):
        self.last_access[slot] = index
