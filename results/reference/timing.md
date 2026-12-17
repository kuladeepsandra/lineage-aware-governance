# Mean time per decision (milliseconds), range of 3 runs, one process

| Input | Corrected policy | Earlier policy | B1 | B2 | B3 | B4 | B5 |
|---|---|---|---|---|---|---|---|
| Automatic permit, low risk (Case 2) | 0.24 to 0.25 | 0.14 to 0.15 | 0.07 to 0.07 | 0.09 to 0.12 | 0.12 to 0.12 | 0.14 to 0.15 | 0.15 to 0.15 |
| Escalation, high risk (Case 1, first request) | 0.24 to 0.25 | 0.14 to 0.15 | 0.07 to 0.07 | 0.10 to 0.11 | 0.13 to 0.14 | 0.15 to 0.15 | 0.16 to 0.17 |
| Permit after owner approval (Case 1) | 0.28 to 0.29 | 0.17 to 0.18 | 0.07 to 0.07 | 0.11 to 0.12 | 0.20 to 0.21 | 0.23 to 0.26 | 0.17 to 0.17 |
| Denial, untrusted destructive action (Case 3) | 0.23 to 0.26 | 0.13 to 0.14 | 0.07 to 0.07 | 0.07 to 0.07 | 0.07 to 0.07 | 0.07 to 0.07 | 0.07 to 0.08 |
| Permit after two approvals (destructive) | 0.27 to 0.31 | 0.15 to 0.16 | 0.07 to 0.07 | 0.07 to 0.07 | 0.07 to 0.07 | 0.07 to 0.08 | 0.07 to 0.08 |
| Ordinary read | 0.14 to 0.15 | 0.10 to 0.11 | 0.07 to 0.07 | 0.08 to 0.08 | 0.08 to 0.09 | 0.09 to 0.09 | 0.08 to 0.10 |

Runs: 126; operations per run: 3,907 to 18,220; measured time per run: 1.00 to 1.32 s.
System: Windows 11, Intel64 Family 6 Model 142 Stepping 10, GenuineIntel, Python 3.15.2, OPA Version: 1.23.0.
