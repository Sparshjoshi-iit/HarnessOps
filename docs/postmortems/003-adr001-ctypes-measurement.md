# Postmortem 003 — ADR-001 lease-loop peak working set read as 0.0 MB

## Summary
The first ADR-001 measurement script reported `peak_ws_mb: 0.0` for the Postgres lease-loop client.
Taken at face value that would understate the client's footprint.

## Impact
A wrong input to the engine decision. No production impact.

## Root cause
The Windows `ctypes` call to `GetProcessMemoryInfo` did not populate `PeakWorkingSetSize` (the struct /
call returned zero), so the script printed 0.0.

## Evidence
`{"ops": 460, "wall_s": 12.02, "cpu_s": 0.109, "peak_ws_mb": 0.0, "ops_per_s": 38.3}` — peak working
set impossible for a running Python process with psycopg.

## Fix
Re-measured the client's working set directly from PowerShell (`Get-Process … .WorkingSet64`) during the
loop: **4 MB**, CPU 0.125 s over 12 s. Recorded the PowerShell-measured value in ADR-001 and treated the
in-script number as unreliable.

## Lesson
Measurement code is code: cross-check a suspicious 0 before recording it. Prefer an external measurement
for OS resource numbers, and state the methodology and host in the ADR.
