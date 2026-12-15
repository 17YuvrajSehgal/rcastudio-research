<!-- Generated from blueprint.yaml by Blueprint/agent/bp_render.py. Edit the yaml, not this file. -->
# Blueprint: a program's threads are stuck in a call that never returns (waiting on a local object no one will serve)

| | |
|---|---|
| Problem class | Process lifecycle (blocked calls) |
| Root cause this blueprint confirms or rejects | Worker threads entered a call that waits for another party (opening a FIFO with no writer, waiting for a child that never exits, reading a pipe no one closes); that party never comes, so the calls never return and the workers stop. |
| Evidence | An LTTng kernel trace only |
| Not used | Logs, metrics, spans, source code |

**When to use this.** A program stops serving although it is alive, uses no CPU and its locks are free.

**Status.** Calibrated on its own v4 runs (27 of 30 found: c 6/6, go 6/6, java 6/6, node 3/6, python 6/6; healthy twins 0 of 10 fired) and swept on all 1498 runs (0 other runs fired). Node's child setting is missed (3 runs): its wait for the child shows only as futex waits in the libuv pool, which count as idle (a measured limit). Not run by an agent yet.

## Part 1. Background

`stuck_calls.py` finds, in one long slice, threads whose last event is a call's entry with no exit for 10 s or more, per process and call, whether the process was working before, and whether its work then stopped (a process that goes on working is waiting on purpose).

Problems that look similar:

- A deadlock (blueprint 14): the threads wait in futex on locks.
- A dependency outage (blueprint 15): the threads wait for a remote peer (recvfrom).

## Part 2. What you need

| Script | What it does | Usage |
|---|---|---|
| `idx_summary.py` | Date, span, health | `idx_summary.py <trace_dir> [--rate SECONDS]` |
| `extract_slice.sh` | Cuts one slice with the events you name | `extract_slice.sh <trace_dir> <date> <time> <secs> <out> '<regex>'` |
| `stuck_calls.py` | In one long slice, threads hung in a non-idle call, whether their process was working before and stopped after; the verdict | `stuck_calls.py <long_slice> <secs>` |

`EV='syscall_(entry|exit)_'`

## Part 3. Procedure

The commands are suggestions that worked on the labelled runs. Change them when the trace needs it.

### Step 1. Know the date, when the trace starts and ends, and whether it is healthy. (`check_trace`)

```
idx_summary.py $TRACE
```

Read from the output: `day`, `trace_start`, `trace_end`, `duration_s`, `lost_events`. Next: `orient`.

### Step 2. Pick a suspect time. (`orient`)

```
idx_summary.py $TRACE --rate 10
```

The last table is the trace data written per 10 s. Take ONE 60 s slice that starts about 20 s BEFORE the program stopped working (or before the suspect time), so the calls that never return start inside it; the baseline time is not used, set it to the same value.

Write down: `fault_time` (start of the suspect slice, HH:MM:SS), `base_time` (start of the baseline slice, HH:MM:SS).

| The step ends with | When | Verdict line | Then |
|---|---|---|---|
| `times_chosen` | both times are chosen |  | go to `measure` |

### Step 3. Run the tool on the slice. (`measure`)

```
extract_slice.sh $TRACE <day> <fault_time> 60 $WORK/s.txt $EV
stuck_calls.py $WORK/s.txt 60
```

One table and one VERDICT line.

| The step ends with | When | Verdict line | Then |
|---|---|---|---|
| `yes` | the tool reads THREADS ARE STUCK IN A CALL THAT NEVER RETURNS | `VERDICT: THREADS ARE STUCK IN A CALL THAT NEVER RETURNS ...` | go to `report` Root cause **confirmed** (`stuck_call`). |
| `no` | the tool reads NO STUCK CALLS | `VERDICT: NO STUCK CALLS ...` | **Stop.** No sign of this fault in the slice. Not this fault. Root cause **rejected**. |

### Report

fault_type: stuck_call. Copy the VERDICT line. Fix: Find the other party the call waits for (the FIFO's writer, the child) and fix it; give such calls a timeout (non-blocking open, waitpid with WNOHANG, poll with a timeout).

## Part 4. Measured, and limits

- Per-run lines: `RESULTS.md` next to this file.
- **Own runs: 27 of 30** (c 6/6, go 6/6, java 6/6, node 3/6, python 6/6); healthy twins 0 of 10 fired.
- **On all 1498 runs:** 0 of the 1458 other runs fired.
- The bars and every later change are in the tool's header, with the reason.
