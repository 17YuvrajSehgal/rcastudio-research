<!-- Generated from blueprint.yaml by Blueprint/agent/bp_render.py. Edit the yaml, not this file. -->
# Blueprint: an audit rule logs a large share of all system calls (audit overhead)

| | |
|---|---|
| Problem class | Observability side effects |
| Root cause this blueprint confirms or rejects | A broad audit rule (all calls of a user, every file access) makes the kernel build a record for each match; kauditd and auditd become some of the busiest threads and every matched call costs more. |
| Evidence | An LTTng kernel trace only |
| Not used | Logs, metrics, spans, source code |

**When to use this.** The host's system CPU rises and many programs get a little slower; audit logs grow fast.

**Status.** Calibrated on its own v4 runs (15 of 15 found: c 3/3, go 3/3, java 3/3, node 3/3, python 3/3; healthy twins 0 of 5 fired) and swept on all 1498 runs (0 other runs fired). C fault run 3 has a corrupt record 7 s after the injection (no event record class with ID 65533): reading its trace from the start stops there, so the calibration saw an empty suspect slice; the sweep cut its slices through the trace index, which skips that packet, and found it. Cut this run through the index (extract_slice.sh does). Not run by an agent yet.

## Part 1. Background

`audit_load.py` counts events and CPU time of the audit threads (kauditd, auditd), now and before.

Problems that look similar:

- A tracer attached with ptrace (blueprint 81): one program is stopped at each call by a tracer process.
- A CPU limit or noisy neighbour (blueprints 1, 2): CPU is taken, not added to each call.

## Part 2. What you need

| Script | What it does | Usage |
|---|---|---|
| `idx_summary.py` | Date, span, health | `idx_summary.py <trace_dir> [--rate SECONDS]` |
| `extract_slice.sh` | Cuts one slice with the events you name | `extract_slice.sh <trace_dir> <date> <time> <secs> <out> '<regex>'` |
| `audit_load.py` | Events and CPU of kauditd and auditd now and before; the verdict | `audit_load.py <baseline_slice> <fault_slice> <secs>` |

`EV='sched_switch|sched_stat_runtime|syscall_entry_(read|recvfrom|write)'`

## Part 3. Procedure

The commands are suggestions that worked on the labelled runs. Change them when the trace needs it.

### Step 1. Know the date, when the trace starts and ends, and whether it is healthy. (`check_trace`)

```
idx_summary.py $TRACE
```

Read from the output: `day`, `trace_start`, `trace_end`, `duration_s`, `lost_events`. Next: `orient`.

### Step 2. Pick a suspect time and a baseline time, 20 s each. (`orient`)

```
idx_summary.py $TRACE --rate 10
```

The last table is the trace data written per 10 s. If you were given a suspect time, take a slice that starts 30 s after it. The baseline slice is the same length, 40 s before the suspect time, with the same traffic. Both must lie inside the trace.

Write down: `fault_time` (start of the suspect slice, HH:MM:SS), `base_time` (start of the baseline slice, HH:MM:SS).

| The step ends with | When | Verdict line | Then |
|---|---|---|---|
| `times_chosen` | both times are chosen |  | go to `measure` |

### Step 3. Run the tool on the slices. (`measure`)

```
extract_slice.sh $TRACE <day> <base_time> 20 $WORK/b.txt $EV
extract_slice.sh $TRACE <day> <fault_time> 20 $WORK/f.txt $EV
audit_load.py $WORK/b.txt $WORK/f.txt 20
```

One table and one VERDICT line. A process that only appeared in the suspect slice is not counted.

| The step ends with | When | Verdict line | Then |
|---|---|---|---|
| `yes` | the tool reads THE AUDIT SYSTEM LOGS A LARGE SHARE OF ALL CALLS | `VERDICT: THE AUDIT SYSTEM LOGS A LARGE SHARE OF ALL CALLS ...` | go to `report` Root cause **confirmed** (`audit_overhead`). |
| `no` | the tool reads NO AUDIT LOAD | `VERDICT: NO AUDIT LOAD ...` | **Stop.** No sign of this fault in the slices. Not this fault. Root cause **rejected**. |

### Report

fault_type: audit_overhead. Copy the VERDICT line. Fix: Narrow the audit rule (auditctl -l, remove '-S all' or wide rules); exclude busy users or paths.

## Part 4. Measured, and limits

- Per-run lines: `RESULTS.md` next to this file.
- **Own runs: 15 of 15** (c 3/3, go 3/3, java 3/3, node 3/3, python 3/3); healthy twins 0 of 5 fired; reversed 0 of 20 fired.
- **On all 1498 runs:** 0 of the 1478 other runs fired.
- The bars and every later change are in the tool's header, with the reason.
