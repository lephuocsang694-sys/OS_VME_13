// Optimal (OPT) page replacement
function runOPT(pages, frameCount) {
  const frames = new Array(frameCount).fill(null);
  const steps = [];

  for (let i = 0; i < pages.length; i++) {
    const page = pages[i];
    const hitIndex = frames.indexOf(page);

    // page hit
    if (hitIndex !== -1) {
      steps.push({
        page: page,
        frames: frames.slice(),
        hit: true,
        victim: null,
        slot: hitIndex
      });
      continue;
    }

    // page fault
    let slot = frames.indexOf(null);
    let victim = null;

    if (slot === -1) {
      // frames are full, find the page used farthest in the future
      let farthest = -1;
      slot = 0;

      for (let j = 0; j < frames.length; j++) {
        const nextUse = pages.indexOf(frames[j], i + 1);

        // not used again -> pick this frame (also breaks ties with first frame)
        if (nextUse === -1) {
          slot = j;
          break;
        }

        if (nextUse > farthest) {
          farthest = nextUse;
          slot = j;
        }
      }

      victim = frames[slot];
    }

    frames[slot] = page;
    steps.push({
      page: page,
      frames: frames.slice(),
      hit: false,
      victim: victim,
      slot: slot
    });
  }

  return steps;
}

module.exports = { runOPT };