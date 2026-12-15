<!-- Generated from blueprint.yaml by Blueprint/agent/bp_render.py. Edit the yaml, not this file. -->
# Blueprint: a program's timers fire much later than it asks for (a large timer slack)

| | |
|---|---|
| Problem class | CPU and scheduling (timers) |
| Root cause this blueprint confirms or rejects | The thread's timer slack (prctl PR_SET_TIMERSLACK, or a cgroup/systemd setting) is large, so the kernel fires its sleeps and timers up to that much late while the CPU is idle. |
| Evidence | An LTTng kernel trace only |
| Not used | Logs, metrics, spans, source code |

**When to use this.** A periodic task runs late or irregularly by a fixed amount, with an idle CPU and no lock or I/O wait.

**Status.** Calibrated on its own v4 runs (6 of 6 found: c 3/3, python 3/3; healthy twins 0 of 2 fired) and swept on all 1498 runs (0 other runs fired). Not run by an agent yet.

## Part 1. Background

`timer_late.py` measures, per process seen in the baseline, how late its hrtimers fire compared with the time it asked for (p90), now and before.

Problems that look similar:

- CPU starvation (blueprint 8): the task is runnable and waits to run, the timer itself fired on time.
- A CPU limit (blueprint 1): the task is throttled after it wakes.

## Part 2. What you need

| Script | What it does | Usage |
|---|---|---|
| `idx_summary.py` | Date, span, health | `idx_summary.py <trace_dir> [--rate SECONDS]` |
| `extract_slice.sh` | Cuts one slice with the events you name | `extract_slice.sh <trace_dir> <date> <time> <secs> <out> '<regex>'` |
| `timer_late.py` | Per process, timer lateness p90 now and before; the verdict | `timer_late.py <baseline_slice> <fault_slice> <secs>` |

`EV='timer_hrtimer_(start|expire_entry)|sched_switch'`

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
timer_late.py $WORK/b.txt $WORK/f.txt 20
```

One table and one VERDICT line. A process that only appeared in the suspect slice is not counted.

| The step ends with | When | Verdict line | Then |
|---|---|---|---|
| `yes` | the tool reads TIMERS FIRE LATE (LARGE TIMER SLACK) | `VERDICT: TIMERS FIRE LATE (LARGE TIMER SLACK) ...` | go to `report` Root cause **confirmed** (`timer_slack`). |
| `no` | the tool reads TIMERS ON TIME | `VERDICT: TIMERS ON TIME ...` | **Stop.** No sign of this fault in the slices. Not this fault. Root cause **rejected**. |

### Report

fault_type: timer_slack. Copy the VERDICT line. Fix: Reset the timer slack (prctl PR_SET_TIMERSLACK, the service's TimerSlackNSec) for latency-sensitive tasks.

## Part 4. Measured, and limits

- Per-run lines: `RESULTS.md` next to this file.
- **Own runs: 6 of 6** (c 3/3, python 3/3); healthy twins 0 of 2 fired; reversed 0 of 8 fired.
- **On all 1498 runs:** 0 of the 1490 other runs fired.
- The bars and every later change are in the tool's header, with the reason.
