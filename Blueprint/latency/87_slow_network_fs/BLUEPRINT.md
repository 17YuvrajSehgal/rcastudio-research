<!-- Generated from blueprint.yaml by Blueprint/agent/bp_render.py. Edit the yaml, not this file. -->
# Blueprint: file create, open and remove calls wait on a slow network file system

| | |
|---|---|
| Problem class | Storage (network file system) |
| Root cause this blueprint confirms or rejects | The program's files are on a network file system (NFS, SMB) whose server or network is slow, so every namespace call waits a round trip. |
| Evidence | An LTTng kernel trace only |
| Not used | Logs, metrics, spans, source code |

**When to use this.** File-heavy work slows down; creates and removes take tens of ms; the local disk is idle.

**Status.** Calibrated on its own v4 runs (15 of 15 found: c 3/3, go 3/3, java 3/3, node 3/3, python 3/3; healthy twins 0 of 5 fired) and swept on all 1498 runs (0 other runs fired). Not run by an agent yet.

## Part 1. Background

`fs_call_wait.py` measures, per process seen in the baseline, its namespace calls (openat, creat, unlink, rename, mkdir) and their mean time, now and before.

Problems that look similar:

- Synchronous writes on a slow local volume (blueprint 86): only writes slow down.
- A slow device (blueprint 65): the block layer shows the time.

## Part 2. What you need

| Script | What it does | Usage |
|---|---|---|
| `idx_summary.py` | Date, span, health | `idx_summary.py <trace_dir> [--rate SECONDS]` |
| `extract_slice.sh` | Cuts one slice with the events you name | `extract_slice.sh <trace_dir> <date> <time> <secs> <out> '<regex>'` |
| `fs_call_wait.py` | Per process, namespace calls and their mean time now and before; the verdict | `fs_call_wait.py <baseline_slice> <fault_slice> <secs>` |

`EV='syscall_(entry|exit)_(openat|open|creat|unlink|unlinkat|rename|renameat|renameat2|mkdir|mkdirat|rmdir)|sched_switch'`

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
fs_call_wait.py $WORK/b.txt $WORK/f.txt 20
```

One table and one VERDICT line. A process that only appeared in the suspect slice is not counted.

| The step ends with | When | Verdict line | Then |
|---|---|---|---|
| `yes` | the tool reads FILE CALLS WAIT ON A SLOW FILE SYSTEM | `VERDICT: FILE CALLS WAIT ON A SLOW FILE SYSTEM ...` | go to `report` Root cause **confirmed** (`slow_network_fs`). |
| `no` | the tool reads NO SLOW FILE CALLS | `VERDICT: NO SLOW FILE CALLS ...` | **Stop.** No sign of this fault in the slices. Not this fault. Root cause **rejected**. |

### Report

fault_type: slow_network_fs. Copy the VERDICT line. Fix: Check the file server and the network to it; keep temporary files on local disk; cache or batch metadata work.

## Part 4. Measured, and limits

- Per-run lines: `RESULTS.md` next to this file.
- **Own runs: 15 of 15** (c 3/3, go 3/3, java 3/3, node 3/3, python 3/3); healthy twins 0 of 5 fired; reversed 0 of 20 fired.
- **On all 1498 runs:** 0 of the 1478 other runs fired.
- The bars and every later change are in the tool's header, with the reason.
