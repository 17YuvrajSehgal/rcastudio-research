<!-- Generated from blueprint.yaml by Blueprint/agent/bp_render.py. Edit the yaml, not this file. -->
# Blueprint: synchronous writes (a log written with O_SYNC) on a slow volume block the request path

| | |
|---|---|
| Problem class | Storage (synchronous writes) |
| Root cause this blueprint confirms or rejects | The program writes synchronously (O_SYNC, or write + fsync) on the request path to a volume that became slow, so every request waits for the device. |
| Evidence | An LTTng kernel trace only |
| Not used | Logs, metrics, spans, source code |

**When to use this.** Requests slow down; CPU, locks and network are fine; the program writes a log or journal on each request.

**Status.** Calibrated on its own v4 runs (9 of 9 found: c 3/3, go 3/3, python 3/3; healthy twins 0 of 3 fired) and swept on all 1498 runs (43 other runs fired: io_cap 15; slow_device 15; anomaly_mem 7; svc_mem_cap 5; writeback_throttle 1). Not run by an agent yet.

## Part 1. Background

`sync_write_wait.py` measures, per process seen in the baseline, write-type calls and their mean time, and its create/remove calls' mean time, now and before.

Problems that look similar:

- A slow network file system (blueprint 87): creates and removes slow down too.
- A slow or capped device (blueprints 65, 66): the program's synchronous writes slow down in exactly the same way; those blueprints check the device and the I/O limit, so run them too.
- Writeback throttling (blueprint 74): buffered writes wait at the dirty limit, not synchronous ones.
- A system logger writing under memory pressure also shows slow writes: check that the slow writer is the program on the request path.

## Part 2. What you need

| Script | What it does | Usage |
|---|---|---|
| `idx_summary.py` | Date, span, health | `idx_summary.py <trace_dir> [--rate SECONDS]` |
| `extract_slice.sh` | Cuts one slice with the events you name | `extract_slice.sh <trace_dir> <date> <time> <secs> <out> '<regex>'` |
| `sync_write_wait.py` | Per process, write calls and namespace calls with their mean time now and before; the verdict | `sync_write_wait.py <baseline_slice> <fault_slice> <secs>` |

`EV='syscall_(entry|exit)_(write|pwrite64|writev|fsync|fdatasync|openat|open|creat|unlink|unlinkat|rename|renameat|renameat2|mkdir|mkdirat)|sched_switch'`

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
sync_write_wait.py $WORK/b.txt $WORK/f.txt 20
```

One table and one VERDICT line. A process that only appeared in the suspect slice is not counted.

| The step ends with | When | Verdict line | Then |
|---|---|---|---|
| `yes` | the tool reads SYNCHRONOUS WRITES WAIT ON A SLOW VOLUME | `VERDICT: SYNCHRONOUS WRITES WAIT ON A SLOW VOLUME ...` | go to `report` Root cause **confirmed** (`slow_log_volume`). |
| `no` | the tool reads NO SLOW SYNCHRONOUS WRITES | `VERDICT: NO SLOW SYNCHRONOUS WRITES ...` | **Stop.** No sign of this fault in the slices. Not this fault. Root cause **rejected**. |

### Report

fault_type: slow_log_volume. Copy the VERDICT line. Fix: Move the log off the request path (buffer it, write it from another thread), drop O_SYNC where it is not needed, or fix the slow volume.

## Part 4. Measured, and limits

- Per-run lines: `RESULTS.md` next to this file.
- **Own runs: 9 of 9** (c 3/3, go 3/3, python 3/3); healthy twins 0 of 3 fired; reversed 0 of 12 fired.
- **On all 1498 runs:** 43 of the 1486 other runs fired (io_cap 15; slow_device 15; anomaly_mem 7; svc_mem_cap 5; writeback_throttle 1); each is named in RESULTS.md and the look-alikes above.
- The bars and every later change are in the tool's header, with the reason.
