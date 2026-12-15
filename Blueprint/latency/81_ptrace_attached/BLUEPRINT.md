<!-- Generated from blueprint.yaml by Blueprint/agent/bp_render.py. Edit the yaml, not this file. -->
# Blueprint: a tracer attached through ptrace stops a program at every system call

| | |
|---|---|
| Problem class | Observability side effects |
| Root cause this blueprint confirms or rejects | A tracer (strace, a debugger) attached with ptrace makes the kernel stop the traced program at every system call and hand control to the tracer; every call costs many times more. |
| Evidence | An LTTng kernel trace only |
| Not used | Logs, metrics, spans, source code |

**When to use this.** A program became many times slower with no change in load, code or resources, maybe after someone debugged it.

**Status.** Calibrated on its own v4 runs (15 of 15 found: c 3/3, go 3/3, java 3/3, node 3/3, python 3/3; healthy twins 0 of 5 fired) and swept on all 1498 runs (0 other runs fired). Not run by an agent yet.

## Part 1. Background

`tracer.py` counts, per process, ptrace calls now and before, and the process it names most (the tracee).

Problems that look similar:

- An audit rule logging every call (blueprint 97): every call costs more, but nothing stops the program and the audit threads are busy, not a tracer.
- A CPU limit (blueprint 1): the program waits to run, it is not stopped per call.

## Part 2. What you need

| Script | What it does | Usage |
|---|---|---|
| `idx_summary.py` | Date, span, health | `idx_summary.py <trace_dir> [--rate SECONDS]` |
| `extract_slice.sh` | Cuts one slice with the events you name | `extract_slice.sh <trace_dir> <date> <time> <secs> <out> '<regex>'` |
| `tracer.py` | Per process, ptrace calls now and before and the most-named tracee; the verdict | `tracer.py <baseline_slice> <fault_slice> <secs>` |

`EV='syscall_entry_ptrace|sched_switch'`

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
tracer.py $WORK/b.txt $WORK/f.txt 20
```

One table and one VERDICT line. A process that only appeared in the suspect slice is not counted.

| The step ends with | When | Verdict line | Then |
|---|---|---|---|
| `yes` | the tool reads A TRACER IS ATTACHED | `VERDICT: A TRACER IS ATTACHED ...` | go to `report` Root cause **confirmed** (`ptrace_attached`). |
| `no` | the tool reads NO TRACER ATTACHED | `VERDICT: NO TRACER ATTACHED ...` | **Stop.** No sign of this fault in the slices. Not this fault. Root cause **rejected**. |

### Report

fault_type: ptrace_attached. Copy the VERDICT line. Fix: Detach the tracer (end the strace or debugger session); find who attached it.

## Part 4. Measured, and limits

- Per-run lines: `RESULTS.md` next to this file.
- **Own runs: 15 of 15** (c 3/3, go 3/3, java 3/3, node 3/3, python 3/3); healthy twins 0 of 5 fired; reversed 0 of 20 fired.
- **On all 1498 runs:** 0 of the 1478 other runs fired.
- The bars and every later change are in the tool's header, with the reason.
