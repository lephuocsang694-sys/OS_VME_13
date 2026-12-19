// Calculate hit/fault counts and rates
function getStats(steps) {
  let hits = 0;
  let faults = 0;

  for (let i = 0; i < steps.length; i++) {
    if (steps[i].hit) {
      hits++;
    } else {
      faults++;
    }
  }

  const total = steps.length;
  const hitRate = total > 0 ? Number(((hits / total) * 100).toFixed(2)) : 0;
  const faultRate = total > 0 ? Number(((faults / total) * 100).toFixed(2)) : 0;

  return {
    total: total,
    hits: hits,
    faults: faults,
    hitRate: hitRate,
    faultRate: faultRate
  };
}

module.exports = { getStats };