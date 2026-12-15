<!-- Generated from blueprint.yaml by Blueprint/agent/bp_render.py. Edit the yaml, not this file. -->
# Blueprint: a client's timeout is shorter than the time the service needs to answer

| | |
|---|---|
| Problem class | Dependencies (timeouts) |
| Root cause this blueprint confirms or rejects | The client's request timeout is shorter than the service's normal answer time, so its waits end by timeout and the work is dropped although the service is healthy. |
| Evidence | An LTTng kernel trace only |
| Not used | Logs, metrics, spans, source code |

**When to use this.** A client reports timeouts against a service that is healthy and answers within its normal time.

**Status.** Calibrated on its own v4 runs (9 of 15 found: c 3/3, go 0/3, java 3/3, node 0/3, python 3/3; healthy twins 0 of 5 fired) and swept on all 1498 runs (0 other runs fired). Go and Node keep request deadlines in event-loop timers, so their waits end by timeout fault or not; this tool cannot see them (a measured limit). Calibrated on slices cut without sched_switch; the other system calls in them named the processes. Not run by an agent yet.

## Part 1. Background

`wait_timeouts.py` counts, per thread of a process seen in the baseline, poll/select waits with a short timeout that ended by timeout, at which timeout value, now and before.

Problems that look similar:

- A dependency outage (blueprint 15): the service does not answer at all.
- Network delay (blueprint 51): answers are late because the network is slow.

## Part 2. What you need

| Script | What it does | Usage |
|---|---|---|
| `idx_summary.py` | Date, span, health | `idx_summary.py <trace_dir> [--rate SECONDS]` |
| `extract_slice.sh` | Cuts one slice with the events you name | `extract_slice.sh <trace_dir> <date> <time> <secs> <out> '<regex>'` |
| `wait_timeouts.py` | Per thread, waits that ended by a short timeout now and before; the verdict | `wait_timeouts.py <baseline_slice> <fault_slice> <secs>` |

`EV='syscall_(entry|exit)_(poll|ppoll|select|pselect6)|sched_switch'`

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
wait_timeouts.py $WORK/b.txt $WORK/f.txt 20
```

One table and one VERDICT line. A process that only appeared in the suspect slice is not counted.

| The step ends with | When | Verdict line | Then |
|---|---|---|---|
| `yes` | the tool reads A CLIENT'S WAITS END BY TIMEOUT | `VERDICT: A CLIENT'S WAITS END BY TIMEOUT ...` | go to `report` Root cause **confirmed** (`short_timeout`). |
| `no` | the tool reads NO TIMEOUT STORM | `VERDICT: NO TIMEOUT STORM ...` | **Stop.** No sign of this fault in the slices. Not this fault. Root cause **rejected**. |

### Report

fault_type: short_timeout. Copy the VERDICT line. Fix: Set the client's timeout above the service's normal answer time (its p99 plus a margin); add a retry with backoff only for real failures.

## Part 4. Measured, and limits

- Per-run lines: `RESULTS.md` next to this file.
- **Own runs: 9 of 15** (c 3/3, go 0/3, java 3/3, node 0/3, python 3/3); healthy twins 0 of 5 fired; reversed 0 of 20 fired.
- **On all 1498 runs:** 0 of the 1478 other runs fired.
- The bars and every later change are in the tool's header, with the reason.
