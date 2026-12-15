<!-- Generated from blueprint.yaml by Blueprint/agent/bp_render.py. Edit the yaml, not this file. -->
# Blueprint: a flood of received packets keeps one CPU in network receive work (softirq storm)

| | |
|---|---|
| Problem class | Network (interrupts) |
| Root cause this blueprint confirms or rejects | A flood of small packets makes the network receive softirq run far more often on one CPU, taking CPU time from the programs there. |
| Evidence | An LTTng kernel trace only |
| Not used | Logs, metrics, spans, source code |

**When to use this.** A program on one CPU slows down while its own work is unchanged; that CPU shows high softirq time.

**Status.** Calibrated on its own v4 runs (9 of 9 found: c 3/3, go 3/3, python 3/3; healthy twins 0 of 3 fired) and swept on all 1498 runs (0 other runs fired). Not run by an agent yet.

## Part 1. Background

`netrx_flood.py` counts network receive softirq (NET_RX) runs and time per CPU, now and before.

Problems that look similar:

- A costlier receive path (blueprint 89): the same number of runs, each much longer.
- CPU starvation by another program (blueprint 8): a program, not softirq, takes the CPU.

## Part 2. What you need

| Script | What it does | Usage |
|---|---|---|
| `idx_summary.py` | Date, span, health | `idx_summary.py <trace_dir> [--rate SECONDS]` |
| `extract_slice.sh` | Cuts one slice with the events you name | `extract_slice.sh <trace_dir> <date> <time> <secs> <out> '<regex>'` |
| `netrx_flood.py` | Per CPU, NET_RX runs and time now and before; the verdict | `netrx_flood.py <baseline_slice> <fault_slice> <secs>` |

`EV='irq_softirq_(entry|exit)'`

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
netrx_flood.py $WORK/b.txt $WORK/f.txt 20
```

One table and one VERDICT line. A process that only appeared in the suspect slice is not counted.

| The step ends with | When | Verdict line | Then |
|---|---|---|---|
| `yes` | the tool reads A PACKET FLOOD KEEPS ONE CPU IN NETWORK RECEIVE WORK | `VERDICT: A PACKET FLOOD KEEPS ONE CPU IN NETWORK RECEIVE WORK ...` | go to `report` Root cause **confirmed** (`softirq_storm`). |
| `no` | the tool reads NO PACKET FLOOD | `VERDICT: NO PACKET FLOOD ...` | **Stop.** No sign of this fault in the slices. Not this fault. Root cause **rejected**. |

### Report

fault_type: softirq_storm. Copy the VERDICT line. Fix: Find and stop the flood's source; spread receive work over CPUs (RSS, RPS); move the program off that CPU.

## Part 4. Measured, and limits

- Per-run lines: `RESULTS.md` next to this file.
- **Own runs: 9 of 9** (c 3/3, go 3/3, python 3/3); healthy twins 0 of 3 fired; reversed 0 of 12 fired.
- **On all 1498 runs:** 0 of the 1486 other runs fired.
- The bars and every later change are in the tool's header, with the reason.
