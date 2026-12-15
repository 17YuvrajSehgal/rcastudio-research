<!-- Generated from blueprint.yaml by Blueprint/agent/bp_render.py. Edit the yaml, not this file. -->
# Blueprint: each received packet costs the kernel many times more (a long firewall rule list on the hot path)

| | |
|---|---|
| Problem class | Network (kernel path) |
| Root cause this blueprint confirms or rejects | Received packets go through much more kernel work each (thousands of netfilter rules checked one by one, a costly hook), so network receive work per packet grows for the same traffic. |
| Evidence | An LTTng kernel trace only |
| Not used | Logs, metrics, spans, source code |

**When to use this.** Network latency and system CPU rise with no change in traffic; firewall or network policy rules were added.

**Status.** Calibrated on its own v4 runs (9 of 9 found: c 3/3, go 3/3, python 3/3; healthy twins 0 of 3 fired) and swept on all 1498 runs (0 other runs fired). Not run by an agent yet.

## Part 1. Background

`netrx_cost.py` measures network receive softirq (NET_RX) runs, their total and mean time, now and before.

Problems that look similar:

- A packet flood (blueprint 90): many more NET_RX runs, each as cheap as before.
- Network delay (blueprint 51): the wait is on the wire, not in kernel CPU.

## Part 2. What you need

| Script | What it does | Usage |
|---|---|---|
| `idx_summary.py` | Date, span, health | `idx_summary.py <trace_dir> [--rate SECONDS]` |
| `extract_slice.sh` | Cuts one slice with the events you name | `extract_slice.sh <trace_dir> <date> <time> <secs> <out> '<regex>'` |
| `netrx_cost.py` | NET_RX runs and their mean time now and before; the verdict | `netrx_cost.py <baseline_slice> <fault_slice> <secs>` |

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
netrx_cost.py $WORK/b.txt $WORK/f.txt 20
```

One table and one VERDICT line. A process that only appeared in the suspect slice is not counted.

| The step ends with | When | Verdict line | Then |
|---|---|---|---|
| `yes` | the tool reads EACH RECEIVED PACKET COSTS THE KERNEL MORE | `VERDICT: EACH RECEIVED PACKET COSTS THE KERNEL MORE ...` | go to `report` Root cause **confirmed** (`kernel_hot_path`). |
| `no` | the tool reads NO COSTLIER RECEIVE PATH | `VERDICT: NO COSTLIER RECEIVE PATH ...` | **Stop.** No sign of this fault in the slices. Not this fault. Root cause **rejected**. |

### Report

fault_type: kernel_hot_path. Copy the VERDICT line. Fix: Shorten the rule list (sets, earlier accept rules, nftables maps); remove costly hooks from the hot path.

## Part 4. Measured, and limits

- Per-run lines: `RESULTS.md` next to this file.
- **Own runs: 9 of 9** (c 3/3, go 3/3, python 3/3); healthy twins 0 of 3 fired; reversed 0 of 12 fired.
- **On all 1498 runs:** 0 of the 1486 other runs fired.
- The bars and every later change are in the tool's header, with the reason.
