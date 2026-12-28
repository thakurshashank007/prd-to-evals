// Offline grader: always passes, so the self-test measures the deterministic checks alone.
module.exports = class PassGrader {
  id() { return 'pass-grader'; }
  async callApi() { return { output: JSON.stringify({ pass: true, score: 1, reason: 'offline self-test grader' }) }; }
};
