class OPT:
    def __init__(self, count):
        pass

    def choose(self, frames, pages, index):
        # The first page never used again wins any tie.
        farthest = -1
        for slot, page in enumerate(frames):
            try:
                next_use = pages.index(page, index + 1)
            except ValueError:
                return slot
            if next_use > farthest:
                farthest, victim = next_use, slot
        return victim

    def touch(self, slot, hit, index):
        # The future reference string is sufficient for OPT.
        pass
