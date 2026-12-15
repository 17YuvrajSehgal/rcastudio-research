<!-- Generated from blueprint.yaml by Blueprint/agent/bp_render.py. Edit the yaml, not this file. -->
# Blueprint: reads fail with I/O errors because the device returns errors for some blocks

| | |
|---|---|
| Problem class | Storage (device) |
| Root cause this blueprint confirms or rejects | The device returns errors for some blocks (bad sectors, a failing disk, a broken volume), so reads of those offsets fail with EIO. |
| Evidence | An LTTng kernel trace only |
| Not used | Logs, metrics, spans, source code |

**When to use this.** A program reports read errors or corrupt data for some files or offsets, while other reads work.

**Status.** Calibrated on its own v4 runs (9 of 9 found: c 3/3, go 3/3, python 3/3; healthy twins 0 of 3 fired) and swept on all 1498 runs (0 other runs fired). Not run by an agent yet.

## Part 1. Background

`read_eio.py` counts, per process seen in the baseline, read calls (read, pread64, readv) failing with EIO (-5), now and before.

Problems that look similar:

- A slow device (blueprint 65): reads succeed but take long.
- A full or frozen file system (blueprints 58, 73): writes and creates fail, not reads.

## Part 2. What you need

| Script | What it does | Usage |
|---|---|---|
| `idx_summary.py` | Date, span, health | `idx_summary.py <trace_dir> [--rate SECONDS]` |
| `extract_slice.sh` | Cuts one slice with the events you name | `extract_slice.sh <trace_dir> <date> <time> <secs> <out> '<regex>'` |
| `read_eio.py` | Per process, read calls failing with EIO now and before; the verdict | `read_eio.py <baseline_slice> <fault_slice> <secs>` |

`EV='syscall_exit_(read|pread64|readv)|sched_switch'`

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
read_eio.py $WORK/b.txt $WORK/f.txt 20
```

One table and one VERDICT line. A process that only appeared in the suspect slice is not counted.

| The step ends with | When | Verdict line | Then |
|---|---|---|---|
| `yes` | the tool reads READS FAIL WITH I/O ERRORS | `VERDICT: READS FAIL WITH I/O ERRORS ...` | go to `report` Root cause **confirmed** (`disk_read_errors`). |
| `no` | the tool reads NO READ I/O ERRORS | `VERDICT: NO READ I/O ERRORS ...` | **Stop.** No sign of this fault in the slices. Not this fault. Root cause **rejected**. |

### Report

fault_type: disk_read_errors. Copy the VERDICT line. Fix: Check the device (SMART, dmesg, the volume's health); restore the bad data from a copy; replace the disk.

## Part 4. Measured, and limits

- Per-run lines: `RESULTS.md` next to this file.
- **Own runs: 9 of 9** (c 3/3, go 3/3, python 3/3); healthy twins 0 of 3 fired; reversed 0 of 12 fired.
- **On all 1498 runs:** 0 of the 1486 other runs fired.
- The bars and every later change are in the tool's header, with the reason.
