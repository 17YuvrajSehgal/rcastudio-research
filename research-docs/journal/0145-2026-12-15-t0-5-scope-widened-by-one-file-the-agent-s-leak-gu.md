# 0145 · deviation · T0.5 scope widened by one file: the agent's leak guard

- **type:** deviation
- **date:** 2026-12-15T13:45-05:00
- **by:** claude
- **stage:** 3 Execute · task T0.3 · side task T0.5
- **engine:** 0.7.0

Blueprint/agent/leakguard.py added to T0.5's scope (owner asked on 15-12-2026 to mask the leaks found in the new runs before any agent run). A scan of fault run 1 of every new problem and language (suspect window) found paths and names that state the fault and are not masked: /tmp/v4neg/..., /sys/fs/cgroup/v4prog and v4pod, /home/<user>/v4_*.log, and the names dm-delay-flush-, hping3, sc_producer. Left visible on purpose: strace, auditctl, auditd, iptables (real evidence, not labels of the test setup). The file is part of the frozen agent (v1.2): the change is listed for the next protocol entry.

**Why:** Owner: go ahead with points 1-3 (mask the known leaks).

**Evidence:** Trillium work/t05_leakscan/; Blueprint/agent/leakguard.py
