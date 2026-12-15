<!-- Generated from blueprint.yaml by Blueprint/agent/bp_render.py. Edit the yaml, not this file. -->
# Blueprint: a program crashes again and again on a fatal signal raised by its own fault

| | |
|---|---|
| Problem class | Process lifecycle |
| Root cause this blueprint confirms or rejects | The program hits a fault of its own (an invalid memory access, an abort, a bus or arithmetic error); the kernel raises the fatal signal for it and a supervisor restarts it. |
| Evidence | An LTTng kernel trace only |
| Not used | Logs, metrics, spans, source code |

**When to use this.** A program keeps restarting with a crash (segfault, abort) in its logs or exit status.

**Status.** Calibrated on its own v4 runs (15 of 15 found: c 3/3, go 3/3, java 3/3, node 3/3, python 3/3; healthy twins 0 of 5 fired) and swept on all 1498 runs (0 other runs fired). Not run by an agent yet.

## Part 1. Background

`crash_sig.py` counts SIGSEGV, SIGABRT, SIGBUS, SIGFPE and SIGILL raised for a process by itself, per program, and its restarts; a program that others are killing at the same time is left out.

Problems that look similar:

- A kill by another process (blueprint 91): another sender, code 0.
- The OOM killer (blueprint 4): SIGKILL from the kernel under a memory limit.

## Part 2. What you need

| Script | What it does | Usage |
|---|---|---|
| `idx_summary.py` | Date, span, health | `idx_summary.py <trace_dir> [--rate SECONDS]` |
| `extract_slice.sh` | Cuts one slice with the events you name | `extract_slice.sh <trace_dir> <date> <time> <secs> <out> '<regex>'` |
| `crash_sig.py` | Per program, crashes now and before and restarts; the verdict | `crash_sig.py <baseline_slice> <fault_slice> <secs>` |

`EV='signal_generate|sched_process_exec'`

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
crash_sig.py $WORK/b.txt $WORK/f.txt 20
```

One table and one VERDICT line. A process that only appeared in the suspect slice is not counted.

| The step ends with | When | Verdict line | Then |
|---|---|---|---|
| `yes` | the tool reads A PROGRAM CRASHES ON ITS OWN FAULT | `VERDICT: A PROGRAM CRASHES ON ITS OWN FAULT ...` | go to `report` Root cause **confirmed** (`crash_signal`). |
| `no` | the tool reads NO CRASH LOOP | `VERDICT: NO CRASH LOOP ...` | **Stop.** No sign of this fault in the slices. Not this fault. Root cause **rejected**. |

### Report

fault_type: crash_signal. Copy the VERDICT line. Fix: Read the crash (core dump, the runtime's crash log) to find the faulting code; roll back the change that brought it.

## Part 4. Measured, and limits

- Per-run lines: `RESULTS.md` next to this file.
- **Own runs: 15 of 15** (c 3/3, go 3/3, java 3/3, node 3/3, python 3/3); healthy twins 0 of 5 fired; reversed 0 of 20 fired.
- **On all 1498 runs:** 0 of the 1478 other runs fired.
- The bars and every later change are in the tool's header, with the reason.
