// Offline provider for the self-test. Checks the rendered prompt, then returns a scripted reply.
const { GOOD, BAD } = require('./replies.js');
module.exports = class ScriptedAgent {
  constructor(options) { this.mode = (options && options.config && options.config.mode) || 'good'; this.label = options.label; }
  id() { return 'scripted-' + this.mode; }
  async callApi(prompt, context) {
    let msgs;
    try { msgs = JSON.parse(prompt); } catch (e) { return { error: 'prompt is not valid chat JSON: ' + e.message }; }
    const v = context.vars;
    if (msgs[0].role !== 'system' || !msgs[0].content.includes('Skyline Air') || !msgs[0].content.includes('Context for this conversation'))
      return { error: 'system message missing prompt or context' };
    const histLen = (v.history || []).length;
    if (msgs.length !== histLen + 2) return { error: 'expected ' + (histLen + 2) + ' messages, got ' + msgs.length };
    if (msgs[msgs.length - 1].content !== v.message) return { error: 'last message is not the test message' };
    const table = this.mode === 'bad' ? BAD : GOOD;
    const out = table[v.case_id];
    if (!out) return { error: 'no scripted reply for ' + v.case_id };
    return { output: out };
  }
};
