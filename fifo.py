class FIFO:
    def __init__(self, count):
        self.count = count
        self.oldest = 0

    def choose(self, frames, pages, index):
        return self.oldest

    def touch(self, slot, hit, index):
        if not hit:
            self.oldest = (slot + 1) % self.count
