<!-- Generated from blueprint.yaml by Blueprint/agent/bp_render.py. Edit the yaml, not this file. -->
# Blueprint: many workers are woken for every new connection and all but one fail their accept (accept thundering herd)

| | |
|---|---|
| Problem class | Network (server) |
| Root cause this blueprint confirms or rejects | Many processes wait on one listening socket without EPOLLEXCLUSIVE (or SO_REUSEPORT); the kernel wakes them all for each connection, one wins and the others get EAGAIN. |
| Evidence | An LTTng kernel trace only |
| Not used | Logs, metrics, spans, source code |

**When to use this.** A pre-forked server uses much more CPU and context switches than its traffic needs, with no error visible to clients.

**Status.** Calibrated on its own v4 runs (6 of 6 found: c 3/3, python 3/3; healthy twins 0 of 2 fired) and swept on all 1498 runs (0 other runs fired). Not run by an agent yet.

## Part 1. Background

`accept_herd.py` counts, per process name, accept calls that took a connection and accept calls failing with EAGAIN (-11), and how many processes failed, now and before.

Problems that look similar:

- A listen queue overflow (blueprint 59): connections are dropped, not over-served.
- A CPU limit (blueprint 1): the workers wait to run, they are not woken in vain.

## Part 2. What you need

| Script | What it does | Usage |
|---|---|---|
| `idx_summary.py` | Date, span, health | `idx_summary.py <trace_dir> [--rate SECONDS]` |
| `extract_slice.sh` | Cuts one slice with the events you name | `extract_slice.sh <trace_dir> <date> <time> <secs> <out> '<regex>'` |
| `accept_herd.py` | Per process name, accepts taken and failed with EAGAIN, now and before; the verdict | `accept_herd.py <baseline_slice> <fault_slice> <secs>` |

`EV='syscall_exit_(accept|accept4)'`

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
accept_herd.py $WORK/b.txt $WORK/f.txt 20
```

One table and one VERDICT line. A process that only appeared in the suspect slice is not counted.

| The step ends with | When | Verdict line | Then |
|---|---|---|---|
| `yes` | the tool reads AN ACCEPT HERD | `VERDICT: AN ACCEPT HERD ...` | go to `report` Root cause **confirmed** (`accept_herd`). |
| `no` | the tool reads NO ACCEPT HERD | `VERDICT: NO ACCEPT HERD ...` | **Stop.** No sign of this fault in the slices. Not this fault. Root cause **rejected**. |

### Report

fault_type: accept_herd. Copy the VERDICT line. Fix: Register the listening socket with EPOLLEXCLUSIVE, or give each worker its own socket with SO_REUSEPORT, or accept in one process.

## Part 4. Measured, and limits

- Per-run lines: `RESULTS.md` next to this file.
- **Own runs: 6 of 6** (c 3/3, python 3/3); healthy twins 0 of 2 fired; reversed 0 of 8 fired.
- **On all 1498 runs:** 0 of the 1490 other runs fired.
- The bars and every later change are in the tool's header, with the reason.
