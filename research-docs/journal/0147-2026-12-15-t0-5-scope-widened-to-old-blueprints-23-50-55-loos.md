# 0147 · deviation · T0.5 scope widened to old blueprints 23, 50, 55 (loose tools)

- **type:** deviation
- **date:** 2026-12-15T14:11-05:00
- **by:** claude
- **stage:** 3 Execute · task T0.3 · side task T0.5
- **engine:** 0.7.0

Owner answered Q-035: widen the scope. Added: Blueprint/latency/23_*, 50_*, 55_* (tools, yaml, RESULTS). Reason: on the 603 runs the old tools had not seen, call_fanout (23/50) fired on 80 runs of other problems and paced_calls (55) on 32. Method as for the new tools: tighten at the mechanism with the runs named in the rule history, re-run on the own runs and on all 1498 runs (no new false alarm, own runs kept). These are frozen v1.2 blueprints: the change goes into the next protocol entry.

**Why:** Owner: 'for Q-035, yes you may widen the scope'.

**Evidence:** research-docs/docs/t0_5-old-tools-on-new-runs.md
