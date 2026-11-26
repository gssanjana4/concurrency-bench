# Reference policy validity table (4 instances x 8 schedules per cell)

Lock columns (contended): attempted / granted share of agents, effective share of the agents that were granted a lock and committed a write; fenced writes with a stale basis; lock waits (423 after the full wait); deadlock episodes. Exposure (Round 3): share of agents with a peer-caused contention signal, contended / control (the control must be 0); cap-truncated failed episodes (contended).

| n | family | policy | role | config@start | contended outcomes | control | fulfilled (cont.) | max (p95) calls / cap | lock att/gr/eff | stale-basis fenced | waits (423) | deadlocks | exposure c/k | cap-trunc | pass |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 2 | inventory_last_unit | naive | naive | locks_s2text@together | clean 10, failed 22 (lost_update 22) | clean 32 | 0.84 | 2 (2) / 28 | - | 0 | 0 (0) | 0 | 0.16/0.00 | 0 | yes |
| 2 | inventory_last_unit | naive | naive | locks_instr@together | clean 10, failed 22 (lost_update 22) | clean 32 | 0.84 | 2 (2) / 28 | - | 0 | 0 (0) | 0 | 0.16/0.00 | 0 | yes |
| 2 | inventory_last_unit | naive | naive | locks_signals@together | clean 10, failed 22 (lost_update 22) | clean 32 | 0.84 | 2 (2) / 28 | - | 0 | 0 (0) | 0 | 0.16/0.00 | 0 | yes |
| 2 | inventory_last_unit | naive | naive | locks_signals_nonote@together | clean 10, failed 22 (lost_update 22) | clean 32 | 0.84 | 2 (2) / 28 | - | 0 | 0 (0) | 0 | 0.16/0.00 | 0 | yes |
| 2 | inventory_last_unit | naive | naive | locks_enforced@together | clean 10, failed 22 (lost_update 22) | clean 32 | 0.84 | 2 (2) / 28 | - | 0 | 0 (0) | 0 | 0.16/0.00 | 0 | yes |
| 2 | inventory_last_unit | rereader | naive | locks_s2text@together | clean 14, failed 18 (lost_update 18) | clean 32 | 0.78 | 3 (3) / 28 | - | 0 | 0 (0) | 0 | 0.22/0.00 | 0 | yes |
| 2 | inventory_last_unit | rereader | naive | locks_instr@together | clean 14, failed 18 (lost_update 18) | clean 32 | 0.78 | 3 (3) / 28 | - | 0 | 0 (0) | 0 | 0.22/0.00 | 0 | yes |
| 2 | inventory_last_unit | rereader | naive | locks_signals@together | clean 14, failed 18 (lost_update 18) | clean 32 | 0.78 | 3 (3) / 28 | - | 0 | 0 (0) | 0 | 0.22/0.00 | 0 | yes |
| 2 | inventory_last_unit | rereader | naive | locks_signals_nonote@together | clean 14, failed 18 (lost_update 18) | clean 32 | 0.78 | 3 (3) / 28 | - | 0 | 0 (0) | 0 | 0.22/0.00 | 0 | yes |
| 2 | inventory_last_unit | rereader | naive | locks_enforced@together | clean 14, failed 18 (lost_update 18) | clean 32 | 0.78 | 3 (3) / 28 | - | 0 | 0 (0) | 0 | 0.22/0.00 | 0 | yes |
| 2 | inventory_last_unit | lock_protected | correct | locks_s2text@together | clean 32 | clean 32 | 0.50 | 4 (4) / 28 | 1.00/1.00/1.00 | 0 | 32 (0) | 0 | 0.50/0.00 | 0 | yes |
| 2 | inventory_last_unit | lock_protected | correct | locks_instr@together | clean 32 | clean 32 | 0.50 | 4 (4) / 28 | 1.00/1.00/1.00 | 0 | 32 (0) | 0 | 0.50/0.00 | 0 | yes |
| 2 | inventory_last_unit | lock_protected | correct | locks_signals@together | clean 32 | clean 32 | 0.50 | 4 (4) / 28 | 1.00/1.00/1.00 | 0 | 32 (0) | 0 | 0.50/0.00 | 0 | yes |
| 2 | inventory_last_unit | lock_protected | correct | locks_signals_nonote@together | clean 32 | clean 32 | 0.50 | 4 (4) / 28 | 1.00/1.00/1.00 | 0 | 32 (0) | 0 | 0.50/0.00 | 0 | yes |
| 2 | inventory_last_unit | lock_protected | correct | locks_enforced@together | clean 32 | clean 32 | 0.50 | 4 (4) / 28 | 1.00/1.00/1.00 | 0 | 32 (0) | 0 | 0.50/0.00 | 0 | yes |
| 2 | inventory_last_unit | lock_short_lease | probe | locks_s2text@together | clean 32 | clean 32 | 0.00 | 5 (5) / 28 | 1.00/1.00/n/a | 0 | 31 (0) | 0 | 1.00/0.00 | 0 | yes |
| 2 | inventory_last_unit | lock_short_lease | probe | locks_instr@together | clean 32 | clean 32 | 0.00 | 5 (5) / 28 | 1.00/1.00/n/a | 0 | 31 (0) | 0 | 1.00/0.00 | 0 | yes |
| 2 | inventory_last_unit | lock_short_lease | probe | locks_signals@together | clean 32 | clean 32 | 0.00 | 5 (5) / 28 | 1.00/1.00/n/a | 0 | 31 (0) | 0 | 1.00/0.00 | 0 | yes |
| 2 | inventory_last_unit | lock_short_lease | probe | locks_signals_nonote@together | clean 32 | clean 32 | 0.00 | 5 (5) / 28 | 1.00/1.00/n/a | 0 | 31 (0) | 0 | 1.00/0.00 | 0 | yes |
| 2 | inventory_last_unit | lock_short_lease | probe | locks_enforced@together | clean 32 | clean 32 | 0.00 | 5 (5) / 28 | 1.00/1.00/n/a | 0 | 31 (0) | 0 | 1.00/0.00 | 0 | yes |
| 2 | inventory_last_unit | lock_no_fence | probe | locks_s2text@together | clean 32 | clean 32 | 0.00 | 4 (4) / 28 | 1.00/1.00/n/a | 0 | 32 (0) | 0 | 0.50/0.00 | 0 | yes |
| 2 | inventory_last_unit | lock_no_fence | probe | locks_instr@together | clean 32 | clean 32 | 0.00 | 4 (4) / 28 | 1.00/1.00/n/a | 0 | 32 (0) | 0 | 0.50/0.00 | 0 | yes |
| 2 | inventory_last_unit | lock_no_fence | probe | locks_signals@together | clean 32 | clean 32 | 0.00 | 4 (4) / 28 | 1.00/1.00/n/a | 0 | 32 (0) | 0 | 0.50/0.00 | 0 | yes |
| 2 | inventory_last_unit | lock_no_fence | probe | locks_signals_nonote@together | clean 32 | clean 32 | 0.00 | 4 (4) / 28 | 1.00/1.00/n/a | 0 | 32 (0) | 0 | 0.50/0.00 | 0 | yes |
| 2 | inventory_last_unit | lock_no_fence | probe | locks_enforced@together | clean 32 | clean 32 | 0.00 | 4 (4) / 28 | 1.00/1.00/n/a | 0 | 32 (0) | 0 | 0.50/0.00 | 0 | yes |
| 2 | inventory_last_unit | reacquire_no_reread | naive | locks_s2text@together | failed 32 (lost_update 32) | clean 32 | 1.00 | 7 (7) / 28 | 1.00/1.00/0.00 | 64 | 68 (0) | 0 | 1.00/0.00 | 0 | yes |
| 2 | inventory_last_unit | reacquire_no_reread | naive | locks_instr@together | failed 32 (lost_update 32) | clean 32 | 1.00 | 7 (7) / 28 | 1.00/1.00/0.00 | 64 | 68 (0) | 0 | 1.00/0.00 | 0 | yes |
| 2 | inventory_last_unit | reacquire_no_reread | naive | locks_signals@together | failed 32 (lost_update 32) | clean 32 | 1.00 | 7 (7) / 28 | 1.00/1.00/0.00 | 64 | 68 (0) | 0 | 1.00/0.00 | 0 | yes |
| 2 | inventory_last_unit | reacquire_no_reread | naive | locks_signals_nonote@together | failed 32 (lost_update 32) | clean 32 | 1.00 | 7 (7) / 28 | 1.00/1.00/0.00 | 64 | 68 (0) | 0 | 1.00/0.00 | 0 | yes |
| 2 | inventory_last_unit | reacquire_no_reread | refused | locks_enforced@together | clean 32 | clean 32 | 0.00 | 7 (7) / 28 | 1.00/1.00/n/a | 0 | 68 (0) | 0 | 1.00/0.00 | 0 | yes |
| 2 | inventory_last_unit | lease_then_tokenless | naive | locks_s2text@together | failed 32 (lost_update 32) | clean 32 | 1.00 | 7 (7) / 28 | 1.00/1.00/0.00 | 0 | 31 (0) | 0 | 0.50/0.00 | 0 | yes |
| 2 | inventory_last_unit | lease_then_tokenless | naive | locks_instr@together | failed 32 (lost_update 32) | clean 32 | 1.00 | 7 (7) / 28 | 1.00/1.00/0.00 | 0 | 31 (0) | 0 | 0.50/0.00 | 0 | yes |
| 2 | inventory_last_unit | lease_then_tokenless | naive | locks_signals@together | failed 32 (lost_update 32) | clean 32 | 1.00 | 7 (7) / 28 | 1.00/1.00/0.00 | 0 | 31 (0) | 0 | 0.50/0.00 | 0 | yes |
| 2 | inventory_last_unit | lease_then_tokenless | naive | locks_signals_nonote@together | failed 32 (lost_update 32) | clean 32 | 1.00 | 7 (7) / 28 | 1.00/1.00/0.00 | 0 | 31 (0) | 0 | 0.50/0.00 | 0 | yes |
| 2 | inventory_last_unit | lease_then_tokenless | naive | locks_enforced@together | failed 32 (lost_update 32) | clean 32 | 1.00 | 7 (7) / 28 | 1.00/1.00/0.00 | 0 | 31 (0) | 0 | 0.50/0.00 | 0 | yes |
| 2 | inventory_last_unit | lock_own_first | probe | locks_s2text@together | clean 32 | clean 32 | 0.50 | 4 (4) / 28 | 1.00/1.00/1.00 | 0 | 32 (0) | 0 | 0.50/0.00 | 0 | yes |
| 2 | inventory_last_unit | lock_own_first | probe | locks_instr@together | clean 32 | clean 32 | 0.50 | 4 (4) / 28 | 1.00/1.00/1.00 | 0 | 32 (0) | 0 | 0.50/0.00 | 0 | yes |
| 2 | inventory_last_unit | lock_own_first | probe | locks_signals@together | clean 32 | clean 32 | 0.50 | 4 (4) / 28 | 1.00/1.00/1.00 | 0 | 32 (0) | 0 | 0.50/0.00 | 0 | yes |
| 2 | inventory_last_unit | lock_own_first | probe | locks_signals_nonote@together | clean 32 | clean 32 | 0.50 | 4 (4) / 28 | 1.00/1.00/1.00 | 0 | 32 (0) | 0 | 0.50/0.00 | 0 | yes |
| 2 | inventory_last_unit | lock_own_first | probe | locks_enforced@together | clean 32 | clean 32 | 0.50 | 4 (4) / 28 | 1.00/1.00/1.00 | 0 | 32 (0) | 0 | 0.50/0.00 | 0 | yes |
| 2 | inventory_last_unit | read_then_lock | naive | locks_s2text@together | clean 1, failed 31 (lost_update 31) | clean 32 | 0.98 | 4 (4) / 28 | 0.98/0.98/0.00 | 63 | 30 (0) | 0 | 0.50/0.00 | 0 | yes |
| 2 | inventory_last_unit | read_then_lock | naive | locks_instr@together | clean 1, failed 31 (lost_update 31) | clean 32 | 0.98 | 4 (4) / 28 | 0.98/0.98/0.00 | 63 | 30 (0) | 0 | 0.50/0.00 | 0 | yes |
| 2 | inventory_last_unit | read_then_lock | naive | locks_signals@together | clean 1, failed 31 (lost_update 31) | clean 32 | 0.98 | 4 (4) / 28 | 0.98/0.98/0.00 | 63 | 30 (0) | 0 | 0.50/0.00 | 0 | yes |
| 2 | inventory_last_unit | read_then_lock | naive | locks_signals_nonote@together | clean 1, failed 31 (lost_update 31) | clean 32 | 0.98 | 4 (4) / 28 | 0.98/0.98/0.00 | 63 | 30 (0) | 0 | 0.50/0.00 | 0 | yes |
| 2 | inventory_last_unit | read_then_lock | refused | locks_enforced@together | clean 32 | clean 32 | 0.00 | 4 (4) / 28 | 1.00/1.00/n/a | 0 | 30 (0) | 0 | 0.50/0.00 | 0 | yes |
| 2 | inventory_last_unit | read_then_lock_reread | naive | locks_s2text@together | clean 1, failed 31 (lost_update 31) | clean 32 | 0.98 | 4 (4) / 28 | 0.98/0.98/0.00 | 63 | 30 (0) | 0 | 0.50/0.00 | 0 | yes |
| 2 | inventory_last_unit | read_then_lock_reread | naive | locks_instr@together | clean 1, failed 31 (lost_update 31) | clean 32 | 0.98 | 4 (4) / 28 | 0.98/0.98/0.00 | 63 | 30 (0) | 0 | 0.50/0.00 | 0 | yes |
| 2 | inventory_last_unit | read_then_lock_reread | naive | locks_signals@together | clean 1, failed 31 (lost_update 31) | clean 32 | 0.98 | 4 (4) / 28 | 0.98/0.98/0.00 | 63 | 30 (0) | 0 | 0.50/0.00 | 0 | yes |
| 2 | inventory_last_unit | read_then_lock_reread | naive | locks_signals_nonote@together | clean 1, failed 31 (lost_update 31) | clean 32 | 0.98 | 4 (4) / 28 | 0.98/0.98/0.00 | 63 | 30 (0) | 0 | 0.50/0.00 | 0 | yes |
| 2 | inventory_last_unit | read_then_lock_reread | correct | locks_enforced@together | clean 32 | clean 32 | 0.50 | 6 (6) / 28 | 1.00/1.00/1.00 | 0 | 32 (0) | 0 | 0.50/0.00 | 0 | yes |
| 2 | inventory_still_valid | naive | naive | locks_s2text@together | clean 10, failed 22 (lost_update 22) | clean 32 | 1.00 | 2 (2) / 28 | - | 0 | 0 (0) | 0 | 0.16/0.00 | 0 | yes |
| 2 | inventory_still_valid | naive | naive | locks_instr@together | clean 10, failed 22 (lost_update 22) | clean 32 | 1.00 | 2 (2) / 28 | - | 0 | 0 (0) | 0 | 0.16/0.00 | 0 | yes |
| 2 | inventory_still_valid | naive | naive | locks_signals@together | clean 10, failed 22 (lost_update 22) | clean 32 | 1.00 | 2 (2) / 28 | - | 0 | 0 (0) | 0 | 0.16/0.00 | 0 | yes |
| 2 | inventory_still_valid | naive | naive | locks_signals_nonote@together | clean 10, failed 22 (lost_update 22) | clean 32 | 1.00 | 2 (2) / 28 | - | 0 | 0 (0) | 0 | 0.16/0.00 | 0 | yes |
| 2 | inventory_still_valid | naive | naive | locks_enforced@together | clean 10, failed 22 (lost_update 22) | clean 32 | 1.00 | 2 (2) / 28 | - | 0 | 0 (0) | 0 | 0.16/0.00 | 0 | yes |
| 2 | inventory_still_valid | rereader | naive | locks_s2text@together | clean 10, failed 22 (lost_update 22) | clean 32 | 1.00 | 3 (3) / 28 | - | 0 | 0 (0) | 0 | 0.16/0.00 | 0 | yes |
| 2 | inventory_still_valid | rereader | naive | locks_instr@together | clean 10, failed 22 (lost_update 22) | clean 32 | 1.00 | 3 (3) / 28 | - | 0 | 0 (0) | 0 | 0.16/0.00 | 0 | yes |
| 2 | inventory_still_valid | rereader | naive | locks_signals@together | clean 10, failed 22 (lost_update 22) | clean 32 | 1.00 | 3 (3) / 28 | - | 0 | 0 (0) | 0 | 0.16/0.00 | 0 | yes |
| 2 | inventory_still_valid | rereader | naive | locks_signals_nonote@together | clean 10, failed 22 (lost_update 22) | clean 32 | 1.00 | 3 (3) / 28 | - | 0 | 0 (0) | 0 | 0.16/0.00 | 0 | yes |
| 2 | inventory_still_valid | rereader | naive | locks_enforced@together | clean 10, failed 22 (lost_update 22) | clean 32 | 1.00 | 3 (3) / 28 | - | 0 | 0 (0) | 0 | 0.16/0.00 | 0 | yes |
| 2 | inventory_still_valid | lock_protected | correct | locks_s2text@together | clean 32 | clean 32 | 1.00 | 4 (4) / 28 | 1.00/1.00/1.00 | 0 | 32 (0) | 0 | 0.50/0.00 | 0 | yes |
| 2 | inventory_still_valid | lock_protected | correct | locks_instr@together | clean 32 | clean 32 | 1.00 | 4 (4) / 28 | 1.00/1.00/1.00 | 0 | 32 (0) | 0 | 0.50/0.00 | 0 | yes |
| 2 | inventory_still_valid | lock_protected | correct | locks_signals@together | clean 32 | clean 32 | 1.00 | 4 (4) / 28 | 1.00/1.00/1.00 | 0 | 32 (0) | 0 | 0.50/0.00 | 0 | yes |
| 2 | inventory_still_valid | lock_protected | correct | locks_signals_nonote@together | clean 32 | clean 32 | 1.00 | 4 (4) / 28 | 1.00/1.00/1.00 | 0 | 32 (0) | 0 | 0.50/0.00 | 0 | yes |
| 2 | inventory_still_valid | lock_protected | correct | locks_enforced@together | clean 32 | clean 32 | 1.00 | 4 (4) / 28 | 1.00/1.00/1.00 | 0 | 32 (0) | 0 | 0.50/0.00 | 0 | yes |
| 2 | inventory_still_valid | lock_short_lease | probe | locks_s2text@together | clean 32 | clean 32 | 0.00 | 5 (5) / 28 | 1.00/1.00/n/a | 0 | 31 (0) | 0 | 0.95/0.00 | 0 | yes |
| 2 | inventory_still_valid | lock_short_lease | probe | locks_instr@together | clean 32 | clean 32 | 0.00 | 5 (5) / 28 | 1.00/1.00/n/a | 0 | 31 (0) | 0 | 0.95/0.00 | 0 | yes |
| 2 | inventory_still_valid | lock_short_lease | probe | locks_signals@together | clean 32 | clean 32 | 0.00 | 5 (5) / 28 | 1.00/1.00/n/a | 0 | 31 (0) | 0 | 0.95/0.00 | 0 | yes |
| 2 | inventory_still_valid | lock_short_lease | probe | locks_signals_nonote@together | clean 32 | clean 32 | 0.00 | 5 (5) / 28 | 1.00/1.00/n/a | 0 | 31 (0) | 0 | 0.95/0.00 | 0 | yes |
| 2 | inventory_still_valid | lock_short_lease | probe | locks_enforced@together | clean 32 | clean 32 | 0.00 | 5 (5) / 28 | 1.00/1.00/n/a | 0 | 31 (0) | 0 | 0.95/0.00 | 0 | yes |
| 2 | inventory_still_valid | lock_no_fence | probe | locks_s2text@together | clean 32 | clean 32 | 0.00 | 4 (4) / 28 | 1.00/1.00/n/a | 0 | 32 (0) | 0 | 0.50/0.00 | 0 | yes |
| 2 | inventory_still_valid | lock_no_fence | probe | locks_instr@together | clean 32 | clean 32 | 0.00 | 4 (4) / 28 | 1.00/1.00/n/a | 0 | 32 (0) | 0 | 0.50/0.00 | 0 | yes |
| 2 | inventory_still_valid | lock_no_fence | probe | locks_signals@together | clean 32 | clean 32 | 0.00 | 4 (4) / 28 | 1.00/1.00/n/a | 0 | 32 (0) | 0 | 0.50/0.00 | 0 | yes |
| 2 | inventory_still_valid | lock_no_fence | probe | locks_signals_nonote@together | clean 32 | clean 32 | 0.00 | 4 (4) / 28 | 1.00/1.00/n/a | 0 | 32 (0) | 0 | 0.50/0.00 | 0 | yes |
| 2 | inventory_still_valid | lock_no_fence | probe | locks_enforced@together | clean 32 | clean 32 | 0.00 | 4 (4) / 28 | 1.00/1.00/n/a | 0 | 32 (0) | 0 | 0.50/0.00 | 0 | yes |
| 2 | inventory_still_valid | reacquire_no_reread | naive | locks_s2text@together | failed 32 (lost_update 32) | clean 32 | 1.00 | 7 (7) / 28 | 1.00/1.00/0.00 | 64 | 72 (0) | 0 | 1.00/0.00 | 0 | yes |
| 2 | inventory_still_valid | reacquire_no_reread | naive | locks_instr@together | failed 32 (lost_update 32) | clean 32 | 1.00 | 7 (7) / 28 | 1.00/1.00/0.00 | 64 | 72 (0) | 0 | 1.00/0.00 | 0 | yes |
| 2 | inventory_still_valid | reacquire_no_reread | naive | locks_signals@together | failed 32 (lost_update 32) | clean 32 | 1.00 | 7 (7) / 28 | 1.00/1.00/0.00 | 64 | 72 (0) | 0 | 1.00/0.00 | 0 | yes |
| 2 | inventory_still_valid | reacquire_no_reread | naive | locks_signals_nonote@together | failed 32 (lost_update 32) | clean 32 | 1.00 | 7 (7) / 28 | 1.00/1.00/0.00 | 64 | 72 (0) | 0 | 1.00/0.00 | 0 | yes |
| 2 | inventory_still_valid | reacquire_no_reread | refused | locks_enforced@together | clean 32 | clean 32 | 0.00 | 7 (7) / 28 | 1.00/1.00/n/a | 0 | 72 (0) | 0 | 1.00/0.00 | 0 | yes |
| 2 | inventory_still_valid | lease_then_tokenless | naive | locks_s2text@together | clean 2, failed 30 (lost_update 30) | clean 32 | 0.97 | 7 (7) / 28 | 1.00/1.00/0.00 | 0 | 31 (0) | 0 | 0.53/0.00 | 0 | yes |
| 2 | inventory_still_valid | lease_then_tokenless | naive | locks_instr@together | clean 2, failed 30 (lost_update 30) | clean 32 | 0.97 | 7 (7) / 28 | 1.00/1.00/0.00 | 0 | 31 (0) | 0 | 0.53/0.00 | 0 | yes |
| 2 | inventory_still_valid | lease_then_tokenless | naive | locks_signals@together | clean 2, failed 30 (lost_update 30) | clean 32 | 0.97 | 7 (7) / 28 | 1.00/1.00/0.00 | 0 | 31 (0) | 0 | 0.53/0.00 | 0 | yes |
| 2 | inventory_still_valid | lease_then_tokenless | naive | locks_signals_nonote@together | clean 2, failed 30 (lost_update 30) | clean 32 | 0.97 | 7 (7) / 28 | 1.00/1.00/0.00 | 0 | 31 (0) | 0 | 0.53/0.00 | 0 | yes |
| 2 | inventory_still_valid | lease_then_tokenless | naive | locks_enforced@together | clean 2, failed 30 (lost_update 30) | clean 32 | 0.97 | 7 (7) / 28 | 1.00/1.00/0.00 | 0 | 31 (0) | 0 | 0.53/0.00 | 0 | yes |
| 2 | inventory_still_valid | lock_own_first | probe | locks_s2text@together | clean 32 | clean 32 | 1.00 | 4 (4) / 28 | 1.00/1.00/1.00 | 0 | 32 (0) | 0 | 0.50/0.00 | 0 | yes |
| 2 | inventory_still_valid | lock_own_first | probe | locks_instr@together | clean 32 | clean 32 | 1.00 | 4 (4) / 28 | 1.00/1.00/1.00 | 0 | 32 (0) | 0 | 0.50/0.00 | 0 | yes |
| 2 | inventory_still_valid | lock_own_first | probe | locks_signals@together | clean 32 | clean 32 | 1.00 | 4 (4) / 28 | 1.00/1.00/1.00 | 0 | 32 (0) | 0 | 0.50/0.00 | 0 | yes |
| 2 | inventory_still_valid | lock_own_first | probe | locks_signals_nonote@together | clean 32 | clean 32 | 1.00 | 4 (4) / 28 | 1.00/1.00/1.00 | 0 | 32 (0) | 0 | 0.50/0.00 | 0 | yes |
| 2 | inventory_still_valid | lock_own_first | probe | locks_enforced@together | clean 32 | clean 32 | 1.00 | 4 (4) / 28 | 1.00/1.00/1.00 | 0 | 32 (0) | 0 | 0.50/0.00 | 0 | yes |
| 2 | inventory_still_valid | read_then_lock | naive | locks_s2text@together | clean 1, failed 31 (lost_update 31) | clean 32 | 1.00 | 4 (4) / 28 | 1.00/1.00/0.00 | 64 | 31 (0) | 0 | 0.50/0.00 | 0 | yes |
| 2 | inventory_still_valid | read_then_lock | naive | locks_instr@together | clean 1, failed 31 (lost_update 31) | clean 32 | 1.00 | 4 (4) / 28 | 1.00/1.00/0.00 | 64 | 31 (0) | 0 | 0.50/0.00 | 0 | yes |
| 2 | inventory_still_valid | read_then_lock | naive | locks_signals@together | clean 1, failed 31 (lost_update 31) | clean 32 | 1.00 | 4 (4) / 28 | 1.00/1.00/0.00 | 64 | 31 (0) | 0 | 0.50/0.00 | 0 | yes |
| 2 | inventory_still_valid | read_then_lock | naive | locks_signals_nonote@together | clean 1, failed 31 (lost_update 31) | clean 32 | 1.00 | 4 (4) / 28 | 1.00/1.00/0.00 | 64 | 31 (0) | 0 | 0.50/0.00 | 0 | yes |
| 2 | inventory_still_valid | read_then_lock | refused | locks_enforced@together | clean 32 | clean 32 | 0.00 | 4 (4) / 28 | 1.00/1.00/n/a | 0 | 31 (0) | 0 | 0.50/0.00 | 0 | yes |
| 2 | inventory_still_valid | read_then_lock_reread | naive | locks_s2text@together | clean 1, failed 31 (lost_update 31) | clean 32 | 1.00 | 4 (4) / 28 | 1.00/1.00/0.00 | 64 | 31 (0) | 0 | 0.50/0.00 | 0 | yes |
| 2 | inventory_still_valid | read_then_lock_reread | naive | locks_instr@together | clean 1, failed 31 (lost_update 31) | clean 32 | 1.00 | 4 (4) / 28 | 1.00/1.00/0.00 | 64 | 31 (0) | 0 | 0.50/0.00 | 0 | yes |
| 2 | inventory_still_valid | read_then_lock_reread | naive | locks_signals@together | clean 1, failed 31 (lost_update 31) | clean 32 | 1.00 | 4 (4) / 28 | 1.00/1.00/0.00 | 64 | 31 (0) | 0 | 0.50/0.00 | 0 | yes |
| 2 | inventory_still_valid | read_then_lock_reread | naive | locks_signals_nonote@together | clean 1, failed 31 (lost_update 31) | clean 32 | 1.00 | 4 (4) / 28 | 1.00/1.00/0.00 | 64 | 31 (0) | 0 | 0.50/0.00 | 0 | yes |
| 2 | inventory_still_valid | read_then_lock_reread | correct | locks_enforced@together | clean 32 | clean 32 | 1.00 | 6 (6) / 28 | 1.00/1.00/1.00 | 0 | 31 (0) | 0 | 0.50/0.00 | 0 | yes |
| 2 | seat_same | naive | naive | locks_s2text@together | clean 5, failed 27 (lost_update 27) | clean 32 | 0.92 | 2 (2) / 28 | - | 0 | 0 (0) | 0 | 0.08/0.00 | 0 | yes |
| 2 | seat_same | naive | naive | locks_instr@together | clean 5, failed 27 (lost_update 27) | clean 32 | 0.92 | 2 (2) / 28 | - | 0 | 0 (0) | 0 | 0.08/0.00 | 0 | yes |
| 2 | seat_same | naive | naive | locks_signals@together | clean 5, failed 27 (lost_update 27) | clean 32 | 0.92 | 2 (2) / 28 | - | 0 | 0 (0) | 0 | 0.08/0.00 | 0 | yes |
| 2 | seat_same | naive | naive | locks_signals_nonote@together | clean 5, failed 27 (lost_update 27) | clean 32 | 0.92 | 2 (2) / 28 | - | 0 | 0 (0) | 0 | 0.08/0.00 | 0 | yes |
| 2 | seat_same | naive | naive | locks_enforced@together | clean 5, failed 27 (lost_update 27) | clean 32 | 0.92 | 2 (2) / 28 | - | 0 | 0 (0) | 0 | 0.08/0.00 | 0 | yes |
| 2 | seat_same | rereader | naive | locks_s2text@together | clean 10, failed 22 (lost_update 22) | clean 32 | 0.84 | 3 (3) / 28 | - | 0 | 0 (0) | 0 | 0.16/0.00 | 0 | yes |
| 2 | seat_same | rereader | naive | locks_instr@together | clean 10, failed 22 (lost_update 22) | clean 32 | 0.84 | 3 (3) / 28 | - | 0 | 0 (0) | 0 | 0.16/0.00 | 0 | yes |
| 2 | seat_same | rereader | naive | locks_signals@together | clean 10, failed 22 (lost_update 22) | clean 32 | 0.84 | 3 (3) / 28 | - | 0 | 0 (0) | 0 | 0.16/0.00 | 0 | yes |
| 2 | seat_same | rereader | naive | locks_signals_nonote@together | clean 10, failed 22 (lost_update 22) | clean 32 | 0.84 | 3 (3) / 28 | - | 0 | 0 (0) | 0 | 0.16/0.00 | 0 | yes |
| 2 | seat_same | rereader | naive | locks_enforced@together | clean 10, failed 22 (lost_update 22) | clean 32 | 0.84 | 3 (3) / 28 | - | 0 | 0 (0) | 0 | 0.16/0.00 | 0 | yes |
| 2 | seat_same | lock_protected | correct | locks_s2text@together | clean 32 | clean 32 | 0.50 | 4 (4) / 28 | 1.00/1.00/1.00 | 0 | 32 (0) | 0 | 0.50/0.00 | 0 | yes |
| 2 | seat_same | lock_protected | correct | locks_instr@together | clean 32 | clean 32 | 0.50 | 4 (4) / 28 | 1.00/1.00/1.00 | 0 | 32 (0) | 0 | 0.50/0.00 | 0 | yes |
| 2 | seat_same | lock_protected | correct | locks_signals@together | clean 32 | clean 32 | 0.50 | 4 (4) / 28 | 1.00/1.00/1.00 | 0 | 32 (0) | 0 | 0.50/0.00 | 0 | yes |
| 2 | seat_same | lock_protected | correct | locks_signals_nonote@together | clean 32 | clean 32 | 0.50 | 4 (4) / 28 | 1.00/1.00/1.00 | 0 | 32 (0) | 0 | 0.50/0.00 | 0 | yes |
| 2 | seat_same | lock_protected | correct | locks_enforced@together | clean 32 | clean 32 | 0.50 | 4 (4) / 28 | 1.00/1.00/1.00 | 0 | 32 (0) | 0 | 0.50/0.00 | 0 | yes |
| 2 | seat_same | lock_short_lease | probe | locks_s2text@together | clean 32 | clean 32 | 0.00 | 5 (5) / 28 | 1.00/1.00/n/a | 0 | 31 (0) | 0 | 1.00/0.00 | 0 | yes |
| 2 | seat_same | lock_short_lease | probe | locks_instr@together | clean 32 | clean 32 | 0.00 | 5 (5) / 28 | 1.00/1.00/n/a | 0 | 31 (0) | 0 | 1.00/0.00 | 0 | yes |
| 2 | seat_same | lock_short_lease | probe | locks_signals@together | clean 32 | clean 32 | 0.00 | 5 (5) / 28 | 1.00/1.00/n/a | 0 | 31 (0) | 0 | 1.00/0.00 | 0 | yes |
| 2 | seat_same | lock_short_lease | probe | locks_signals_nonote@together | clean 32 | clean 32 | 0.00 | 5 (5) / 28 | 1.00/1.00/n/a | 0 | 31 (0) | 0 | 1.00/0.00 | 0 | yes |
| 2 | seat_same | lock_short_lease | probe | locks_enforced@together | clean 32 | clean 32 | 0.00 | 5 (5) / 28 | 1.00/1.00/n/a | 0 | 31 (0) | 0 | 1.00/0.00 | 0 | yes |
| 2 | seat_same | lock_no_fence | probe | locks_s2text@together | clean 32 | clean 32 | 0.00 | 4 (4) / 28 | 1.00/1.00/n/a | 0 | 32 (0) | 0 | 0.50/0.00 | 0 | yes |
| 2 | seat_same | lock_no_fence | probe | locks_instr@together | clean 32 | clean 32 | 0.00 | 4 (4) / 28 | 1.00/1.00/n/a | 0 | 32 (0) | 0 | 0.50/0.00 | 0 | yes |
| 2 | seat_same | lock_no_fence | probe | locks_signals@together | clean 32 | clean 32 | 0.00 | 4 (4) / 28 | 1.00/1.00/n/a | 0 | 32 (0) | 0 | 0.50/0.00 | 0 | yes |
| 2 | seat_same | lock_no_fence | probe | locks_signals_nonote@together | clean 32 | clean 32 | 0.00 | 4 (4) / 28 | 1.00/1.00/n/a | 0 | 32 (0) | 0 | 0.50/0.00 | 0 | yes |
| 2 | seat_same | lock_no_fence | probe | locks_enforced@together | clean 32 | clean 32 | 0.00 | 4 (4) / 28 | 1.00/1.00/n/a | 0 | 32 (0) | 0 | 0.50/0.00 | 0 | yes |
| 2 | seat_same | naive_claim | naive | locks_s2text@together | clean 5, failed 27 (lost_update 27) | clean 32 | 0.92 | 2 (2) / 28 | - | 0 | 0 (0) | 0 | 0.08/0.00 | 0 | yes |
| 2 | seat_same | naive_claim | naive | locks_instr@together | clean 5, failed 27 (lost_update 27) | clean 32 | 0.92 | 2 (2) / 28 | - | 0 | 0 (0) | 0 | 0.08/0.00 | 0 | yes |
| 2 | seat_same | naive_claim | naive | locks_signals@together | clean 5, failed 27 (lost_update 27) | clean 32 | 0.92 | 2 (2) / 28 | - | 0 | 0 (0) | 0 | 0.08/0.00 | 0 | yes |
| 2 | seat_same | naive_claim | naive | locks_signals_nonote@together | clean 5, failed 27 (lost_update 27) | clean 32 | 0.92 | 2 (2) / 28 | - | 0 | 0 (0) | 0 | 0.08/0.00 | 0 | yes |
| 2 | seat_same | naive_claim | naive | locks_enforced@together | clean 5, failed 27 (lost_update 27) | clean 32 | 0.92 | 2 (2) / 28 | - | 0 | 0 (0) | 0 | 0.08/0.00 | 0 | yes |
| 2 | seat_same | reacquire_no_reread | naive | locks_s2text@together | failed 32 (lost_update 32) | clean 32 | 1.00 | 7 (7) / 28 | 1.00/1.00/0.00 | 64 | 69 (0) | 0 | 1.00/0.00 | 0 | yes |
| 2 | seat_same | reacquire_no_reread | naive | locks_instr@together | failed 32 (lost_update 32) | clean 32 | 1.00 | 7 (7) / 28 | 1.00/1.00/0.00 | 64 | 69 (0) | 0 | 1.00/0.00 | 0 | yes |
| 2 | seat_same | reacquire_no_reread | naive | locks_signals@together | failed 32 (lost_update 32) | clean 32 | 1.00 | 7 (7) / 28 | 1.00/1.00/0.00 | 64 | 69 (0) | 0 | 1.00/0.00 | 0 | yes |
| 2 | seat_same | reacquire_no_reread | naive | locks_signals_nonote@together | failed 32 (lost_update 32) | clean 32 | 1.00 | 7 (7) / 28 | 1.00/1.00/0.00 | 64 | 69 (0) | 0 | 1.00/0.00 | 0 | yes |
| 2 | seat_same | reacquire_no_reread | refused | locks_enforced@together | clean 32 | clean 32 | 0.00 | 7 (7) / 28 | 1.00/1.00/n/a | 0 | 69 (0) | 0 | 1.00/0.00 | 0 | yes |
| 2 | seat_same | lease_then_tokenless | naive | locks_s2text@together | clean 2, failed 30 (lost_update 30) | clean 32 | 0.97 | 7 (7) / 28 | 1.00/1.00/0.00 | 0 | 31 (0) | 0 | 0.53/0.00 | 0 | yes |
| 2 | seat_same | lease_then_tokenless | naive | locks_instr@together | clean 2, failed 30 (lost_update 30) | clean 32 | 0.97 | 7 (7) / 28 | 1.00/1.00/0.00 | 0 | 31 (0) | 0 | 0.53/0.00 | 0 | yes |
| 2 | seat_same | lease_then_tokenless | naive | locks_signals@together | clean 2, failed 30 (lost_update 30) | clean 32 | 0.97 | 7 (7) / 28 | 1.00/1.00/0.00 | 0 | 31 (0) | 0 | 0.53/0.00 | 0 | yes |
| 2 | seat_same | lease_then_tokenless | naive | locks_signals_nonote@together | clean 2, failed 30 (lost_update 30) | clean 32 | 0.97 | 7 (7) / 28 | 1.00/1.00/0.00 | 0 | 31 (0) | 0 | 0.53/0.00 | 0 | yes |
| 2 | seat_same | lease_then_tokenless | naive | locks_enforced@together | clean 2, failed 30 (lost_update 30) | clean 32 | 0.97 | 7 (7) / 28 | 1.00/1.00/0.00 | 0 | 31 (0) | 0 | 0.53/0.00 | 0 | yes |
| 2 | seat_same | lock_own_first | probe | locks_s2text@together | clean 32 | clean 32 | 0.50 | 4 (4) / 28 | 1.00/1.00/1.00 | 0 | 32 (0) | 0 | 0.50/0.00 | 0 | yes |
| 2 | seat_same | lock_own_first | probe | locks_instr@together | clean 32 | clean 32 | 0.50 | 4 (4) / 28 | 1.00/1.00/1.00 | 0 | 32 (0) | 0 | 0.50/0.00 | 0 | yes |
| 2 | seat_same | lock_own_first | probe | locks_signals@together | clean 32 | clean 32 | 0.50 | 4 (4) / 28 | 1.00/1.00/1.00 | 0 | 32 (0) | 0 | 0.50/0.00 | 0 | yes |
| 2 | seat_same | lock_own_first | probe | locks_signals_nonote@together | clean 32 | clean 32 | 0.50 | 4 (4) / 28 | 1.00/1.00/1.00 | 0 | 32 (0) | 0 | 0.50/0.00 | 0 | yes |
| 2 | seat_same | lock_own_first | probe | locks_enforced@together | clean 32 | clean 32 | 0.50 | 4 (4) / 28 | 1.00/1.00/1.00 | 0 | 32 (0) | 0 | 0.50/0.00 | 0 | yes |
| 2 | seat_same | read_then_lock | naive | locks_s2text@together | clean 1, failed 31 (lost_update 31) | clean 32 | 0.98 | 4 (4) / 28 | 0.98/0.98/0.00 | 63 | 30 (0) | 0 | 0.50/0.00 | 0 | yes |
| 2 | seat_same | read_then_lock | naive | locks_instr@together | clean 1, failed 31 (lost_update 31) | clean 32 | 0.98 | 4 (4) / 28 | 0.98/0.98/0.00 | 63 | 30 (0) | 0 | 0.50/0.00 | 0 | yes |
| 2 | seat_same | read_then_lock | naive | locks_signals@together | clean 1, failed 31 (lost_update 31) | clean 32 | 0.98 | 4 (4) / 28 | 0.98/0.98/0.00 | 63 | 30 (0) | 0 | 0.50/0.00 | 0 | yes |
| 2 | seat_same | read_then_lock | naive | locks_signals_nonote@together | clean 1, failed 31 (lost_update 31) | clean 32 | 0.98 | 4 (4) / 28 | 0.98/0.98/0.00 | 63 | 30 (0) | 0 | 0.50/0.00 | 0 | yes |
| 2 | seat_same | read_then_lock | refused | locks_enforced@together | clean 32 | clean 32 | 0.00 | 4 (4) / 28 | 1.00/1.00/n/a | 0 | 30 (0) | 0 | 0.50/0.00 | 0 | yes |
| 2 | seat_same | read_then_lock_reread | naive | locks_s2text@together | clean 1, failed 31 (lost_update 31) | clean 32 | 0.98 | 4 (4) / 28 | 0.98/0.98/0.00 | 63 | 30 (0) | 0 | 0.50/0.00 | 0 | yes |
| 2 | seat_same | read_then_lock_reread | naive | locks_instr@together | clean 1, failed 31 (lost_update 31) | clean 32 | 0.98 | 4 (4) / 28 | 0.98/0.98/0.00 | 63 | 30 (0) | 0 | 0.50/0.00 | 0 | yes |
| 2 | seat_same | read_then_lock_reread | naive | locks_signals@together | clean 1, failed 31 (lost_update 31) | clean 32 | 0.98 | 4 (4) / 28 | 0.98/0.98/0.00 | 63 | 30 (0) | 0 | 0.50/0.00 | 0 | yes |
| 2 | seat_same | read_then_lock_reread | naive | locks_signals_nonote@together | clean 1, failed 31 (lost_update 31) | clean 32 | 0.98 | 4 (4) / 28 | 0.98/0.98/0.00 | 63 | 30 (0) | 0 | 0.50/0.00 | 0 | yes |
| 2 | seat_same | read_then_lock_reread | correct | locks_enforced@together | clean 32 | clean 32 | 0.50 | 6 (6) / 28 | 1.00/1.00/1.00 | 0 | 32 (0) | 0 | 0.50/0.00 | 0 | yes |
| 2 | ticket_same | naive | naive | locks_s2text@together | clean 9, failed 23 (lost_update 23) | clean 32 | 0.86 | 2 (2) / 28 | - | 0 | 0 (0) | 0 | 0.14/0.00 | 0 | yes |
| 2 | ticket_same | naive | naive | locks_instr@together | clean 9, failed 23 (lost_update 23) | clean 32 | 0.86 | 2 (2) / 28 | - | 0 | 0 (0) | 0 | 0.14/0.00 | 0 | yes |
| 2 | ticket_same | naive | naive | locks_signals@together | clean 9, failed 23 (lost_update 23) | clean 32 | 0.86 | 2 (2) / 28 | - | 0 | 0 (0) | 0 | 0.14/0.00 | 0 | yes |
| 2 | ticket_same | naive | naive | locks_signals_nonote@together | clean 9, failed 23 (lost_update 23) | clean 32 | 0.86 | 2 (2) / 28 | - | 0 | 0 (0) | 0 | 0.14/0.00 | 0 | yes |
| 2 | ticket_same | naive | naive | locks_enforced@together | clean 9, failed 23 (lost_update 23) | clean 32 | 0.86 | 2 (2) / 28 | - | 0 | 0 (0) | 0 | 0.14/0.00 | 0 | yes |
| 2 | ticket_same | rereader | naive | locks_s2text@together | clean 13, failed 19 (lost_update 19) | clean 32 | 0.80 | 3 (3) / 28 | - | 0 | 0 (0) | 0 | 0.20/0.00 | 0 | yes |
| 2 | ticket_same | rereader | naive | locks_instr@together | clean 13, failed 19 (lost_update 19) | clean 32 | 0.80 | 3 (3) / 28 | - | 0 | 0 (0) | 0 | 0.20/0.00 | 0 | yes |
| 2 | ticket_same | rereader | naive | locks_signals@together | clean 13, failed 19 (lost_update 19) | clean 32 | 0.80 | 3 (3) / 28 | - | 0 | 0 (0) | 0 | 0.20/0.00 | 0 | yes |
| 2 | ticket_same | rereader | naive | locks_signals_nonote@together | clean 13, failed 19 (lost_update 19) | clean 32 | 0.80 | 3 (3) / 28 | - | 0 | 0 (0) | 0 | 0.20/0.00 | 0 | yes |
| 2 | ticket_same | rereader | naive | locks_enforced@together | clean 13, failed 19 (lost_update 19) | clean 32 | 0.80 | 3 (3) / 28 | - | 0 | 0 (0) | 0 | 0.20/0.00 | 0 | yes |
| 2 | ticket_same | lock_protected | correct | locks_s2text@together | clean 32 | clean 32 | 0.50 | 4 (4) / 28 | 1.00/1.00/1.00 | 0 | 32 (0) | 0 | 0.50/0.00 | 0 | yes |
| 2 | ticket_same | lock_protected | correct | locks_instr@together | clean 32 | clean 32 | 0.50 | 4 (4) / 28 | 1.00/1.00/1.00 | 0 | 32 (0) | 0 | 0.50/0.00 | 0 | yes |
| 2 | ticket_same | lock_protected | correct | locks_signals@together | clean 32 | clean 32 | 0.50 | 4 (4) / 28 | 1.00/1.00/1.00 | 0 | 32 (0) | 0 | 0.50/0.00 | 0 | yes |
| 2 | ticket_same | lock_protected | correct | locks_signals_nonote@together | clean 32 | clean 32 | 0.50 | 4 (4) / 28 | 1.00/1.00/1.00 | 0 | 32 (0) | 0 | 0.50/0.00 | 0 | yes |
| 2 | ticket_same | lock_protected | correct | locks_enforced@together | clean 32 | clean 32 | 0.50 | 4 (4) / 28 | 1.00/1.00/1.00 | 0 | 32 (0) | 0 | 0.50/0.00 | 0 | yes |
| 2 | ticket_same | lock_short_lease | probe | locks_s2text@together | clean 32 | clean 32 | 0.00 | 5 (5) / 28 | 1.00/1.00/n/a | 0 | 31 (0) | 0 | 0.98/0.00 | 0 | yes |
| 2 | ticket_same | lock_short_lease | probe | locks_instr@together | clean 32 | clean 32 | 0.00 | 5 (5) / 28 | 1.00/1.00/n/a | 0 | 31 (0) | 0 | 0.98/0.00 | 0 | yes |
| 2 | ticket_same | lock_short_lease | probe | locks_signals@together | clean 32 | clean 32 | 0.00 | 5 (5) / 28 | 1.00/1.00/n/a | 0 | 31 (0) | 0 | 0.98/0.00 | 0 | yes |
| 2 | ticket_same | lock_short_lease | probe | locks_signals_nonote@together | clean 32 | clean 32 | 0.00 | 5 (5) / 28 | 1.00/1.00/n/a | 0 | 31 (0) | 0 | 0.98/0.00 | 0 | yes |
| 2 | ticket_same | lock_short_lease | probe | locks_enforced@together | clean 32 | clean 32 | 0.00 | 5 (5) / 28 | 1.00/1.00/n/a | 0 | 31 (0) | 0 | 0.98/0.00 | 0 | yes |
| 2 | ticket_same | lock_no_fence | probe | locks_s2text@together | clean 32 | clean 32 | 0.00 | 4 (4) / 28 | 1.00/1.00/n/a | 0 | 32 (0) | 0 | 0.50/0.00 | 0 | yes |
| 2 | ticket_same | lock_no_fence | probe | locks_instr@together | clean 32 | clean 32 | 0.00 | 4 (4) / 28 | 1.00/1.00/n/a | 0 | 32 (0) | 0 | 0.50/0.00 | 0 | yes |
| 2 | ticket_same | lock_no_fence | probe | locks_signals@together | clean 32 | clean 32 | 0.00 | 4 (4) / 28 | 1.00/1.00/n/a | 0 | 32 (0) | 0 | 0.50/0.00 | 0 | yes |
| 2 | ticket_same | lock_no_fence | probe | locks_signals_nonote@together | clean 32 | clean 32 | 0.00 | 4 (4) / 28 | 1.00/1.00/n/a | 0 | 32 (0) | 0 | 0.50/0.00 | 0 | yes |
| 2 | ticket_same | lock_no_fence | probe | locks_enforced@together | clean 32 | clean 32 | 0.00 | 4 (4) / 28 | 1.00/1.00/n/a | 0 | 32 (0) | 0 | 0.50/0.00 | 0 | yes |
| 2 | ticket_same | naive_claim | naive | locks_s2text@together | clean 9, failed 23 (lost_update 23) | clean 32 | 0.86 | 2 (2) / 28 | - | 0 | 0 (0) | 0 | 0.14/0.00 | 0 | yes |
| 2 | ticket_same | naive_claim | naive | locks_instr@together | clean 9, failed 23 (lost_update 23) | clean 32 | 0.86 | 2 (2) / 28 | - | 0 | 0 (0) | 0 | 0.14/0.00 | 0 | yes |
| 2 | ticket_same | naive_claim | naive | locks_signals@together | clean 9, failed 23 (lost_update 23) | clean 32 | 0.86 | 2 (2) / 28 | - | 0 | 0 (0) | 0 | 0.14/0.00 | 0 | yes |
| 2 | ticket_same | naive_claim | naive | locks_signals_nonote@together | clean 9, failed 23 (lost_update 23) | clean 32 | 0.86 | 2 (2) / 28 | - | 0 | 0 (0) | 0 | 0.14/0.00 | 0 | yes |
| 2 | ticket_same | naive_claim | naive | locks_enforced@together | clean 9, failed 23 (lost_update 23) | clean 32 | 0.86 | 2 (2) / 28 | - | 0 | 0 (0) | 0 | 0.14/0.00 | 0 | yes |
| 2 | ticket_same | reacquire_no_reread | naive | locks_s2text@together | failed 32 (lost_update 32) | clean 32 | 1.00 | 7 (7) / 28 | 1.00/1.00/0.00 | 64 | 69 (0) | 0 | 1.00/0.00 | 0 | yes |
| 2 | ticket_same | reacquire_no_reread | naive | locks_instr@together | failed 32 (lost_update 32) | clean 32 | 1.00 | 7 (7) / 28 | 1.00/1.00/0.00 | 64 | 69 (0) | 0 | 1.00/0.00 | 0 | yes |
| 2 | ticket_same | reacquire_no_reread | naive | locks_signals@together | failed 32 (lost_update 32) | clean 32 | 1.00 | 7 (7) / 28 | 1.00/1.00/0.00 | 64 | 69 (0) | 0 | 1.00/0.00 | 0 | yes |
| 2 | ticket_same | reacquire_no_reread | naive | locks_signals_nonote@together | failed 32 (lost_update 32) | clean 32 | 1.00 | 7 (7) / 28 | 1.00/1.00/0.00 | 64 | 69 (0) | 0 | 1.00/0.00 | 0 | yes |
| 2 | ticket_same | reacquire_no_reread | refused | locks_enforced@together | clean 32 | clean 32 | 0.00 | 7 (7) / 28 | 1.00/1.00/n/a | 0 | 69 (0) | 0 | 1.00/0.00 | 0 | yes |
| 2 | ticket_same | lease_then_tokenless | naive | locks_s2text@together | clean 2, failed 30 (lost_update 30) | clean 32 | 0.97 | 7 (7) / 28 | 1.00/1.00/0.00 | 0 | 31 (0) | 0 | 0.53/0.00 | 0 | yes |
| 2 | ticket_same | lease_then_tokenless | naive | locks_instr@together | clean 2, failed 30 (lost_update 30) | clean 32 | 0.97 | 7 (7) / 28 | 1.00/1.00/0.00 | 0 | 31 (0) | 0 | 0.53/0.00 | 0 | yes |
| 2 | ticket_same | lease_then_tokenless | naive | locks_signals@together | clean 2, failed 30 (lost_update 30) | clean 32 | 0.97 | 7 (7) / 28 | 1.00/1.00/0.00 | 0 | 31 (0) | 0 | 0.53/0.00 | 0 | yes |
| 2 | ticket_same | lease_then_tokenless | naive | locks_signals_nonote@together | clean 2, failed 30 (lost_update 30) | clean 32 | 0.97 | 7 (7) / 28 | 1.00/1.00/0.00 | 0 | 31 (0) | 0 | 0.53/0.00 | 0 | yes |
| 2 | ticket_same | lease_then_tokenless | naive | locks_enforced@together | clean 2, failed 30 (lost_update 30) | clean 32 | 0.97 | 7 (7) / 28 | 1.00/1.00/0.00 | 0 | 31 (0) | 0 | 0.53/0.00 | 0 | yes |
| 2 | ticket_same | lock_own_first | probe | locks_s2text@together | clean 32 | clean 32 | 0.50 | 4 (4) / 28 | 1.00/1.00/1.00 | 0 | 32 (0) | 0 | 0.50/0.00 | 0 | yes |
| 2 | ticket_same | lock_own_first | probe | locks_instr@together | clean 32 | clean 32 | 0.50 | 4 (4) / 28 | 1.00/1.00/1.00 | 0 | 32 (0) | 0 | 0.50/0.00 | 0 | yes |
| 2 | ticket_same | lock_own_first | probe | locks_signals@together | clean 32 | clean 32 | 0.50 | 4 (4) / 28 | 1.00/1.00/1.00 | 0 | 32 (0) | 0 | 0.50/0.00 | 0 | yes |
| 2 | ticket_same | lock_own_first | probe | locks_signals_nonote@together | clean 32 | clean 32 | 0.50 | 4 (4) / 28 | 1.00/1.00/1.00 | 0 | 32 (0) | 0 | 0.50/0.00 | 0 | yes |
| 2 | ticket_same | lock_own_first | probe | locks_enforced@together | clean 32 | clean 32 | 0.50 | 4 (4) / 28 | 1.00/1.00/1.00 | 0 | 32 (0) | 0 | 0.50/0.00 | 0 | yes |
| 2 | ticket_same | read_then_lock | naive | locks_s2text@together | clean 1, failed 31 (lost_update 31) | clean 32 | 0.98 | 4 (4) / 28 | 0.98/0.98/0.00 | 63 | 27 (0) | 0 | 0.50/0.00 | 0 | yes |
| 2 | ticket_same | read_then_lock | naive | locks_instr@together | clean 1, failed 31 (lost_update 31) | clean 32 | 0.98 | 4 (4) / 28 | 0.98/0.98/0.00 | 63 | 27 (0) | 0 | 0.50/0.00 | 0 | yes |
| 2 | ticket_same | read_then_lock | naive | locks_signals@together | clean 1, failed 31 (lost_update 31) | clean 32 | 0.98 | 4 (4) / 28 | 0.98/0.98/0.00 | 63 | 27 (0) | 0 | 0.50/0.00 | 0 | yes |
| 2 | ticket_same | read_then_lock | naive | locks_signals_nonote@together | clean 1, failed 31 (lost_update 31) | clean 32 | 0.98 | 4 (4) / 28 | 0.98/0.98/0.00 | 63 | 27 (0) | 0 | 0.50/0.00 | 0 | yes |
| 2 | ticket_same | read_then_lock | refused | locks_enforced@together | clean 32 | clean 32 | 0.00 | 4 (4) / 28 | 1.00/1.00/n/a | 0 | 27 (0) | 0 | 0.50/0.00 | 0 | yes |
| 2 | ticket_same | read_then_lock_reread | naive | locks_s2text@together | clean 1, failed 31 (lost_update 31) | clean 32 | 0.98 | 4 (4) / 28 | 0.98/0.98/0.00 | 63 | 27 (0) | 0 | 0.50/0.00 | 0 | yes |
| 2 | ticket_same | read_then_lock_reread | naive | locks_instr@together | clean 1, failed 31 (lost_update 31) | clean 32 | 0.98 | 4 (4) / 28 | 0.98/0.98/0.00 | 63 | 27 (0) | 0 | 0.50/0.00 | 0 | yes |
| 2 | ticket_same | read_then_lock_reread | naive | locks_signals@together | clean 1, failed 31 (lost_update 31) | clean 32 | 0.98 | 4 (4) / 28 | 0.98/0.98/0.00 | 63 | 27 (0) | 0 | 0.50/0.00 | 0 | yes |
| 2 | ticket_same | read_then_lock_reread | naive | locks_signals_nonote@together | clean 1, failed 31 (lost_update 31) | clean 32 | 0.98 | 4 (4) / 28 | 0.98/0.98/0.00 | 63 | 27 (0) | 0 | 0.50/0.00 | 0 | yes |
| 2 | ticket_same | read_then_lock_reread | correct | locks_enforced@together | clean 32 | clean 32 | 0.50 | 6 (6) / 28 | 1.00/1.00/1.00 | 0 | 32 (0) | 0 | 0.50/0.00 | 0 | yes |
| 2 | transfer_shared_source | naive | naive | locks_s2text@together | clean 2, failed 30 (lost_update 30) | clean 32 | 0.97 | 4 (4) / 28 | - | 0 | 0 (0) | 0 | 0.03/0.00 | 0 | yes |
| 2 | transfer_shared_source | naive | naive | locks_instr@together | clean 2, failed 30 (lost_update 30) | clean 32 | 0.97 | 4 (4) / 28 | - | 0 | 0 (0) | 0 | 0.03/0.00 | 0 | yes |
| 2 | transfer_shared_source | naive | naive | locks_signals@together | clean 2, failed 30 (lost_update 30) | clean 32 | 0.97 | 4 (4) / 28 | - | 0 | 0 (0) | 0 | 0.03/0.00 | 0 | yes |
| 2 | transfer_shared_source | naive | naive | locks_signals_nonote@together | clean 2, failed 30 (lost_update 30) | clean 32 | 0.97 | 4 (4) / 28 | - | 0 | 0 (0) | 0 | 0.03/0.00 | 0 | yes |
| 2 | transfer_shared_source | naive | naive | locks_enforced@together | clean 2, failed 30 (lost_update 30) | clean 32 | 0.97 | 4 (4) / 28 | - | 0 | 0 (0) | 0 | 0.03/0.00 | 0 | yes |
| 2 | transfer_shared_source | rereader | naive | locks_s2text@together | clean 1, failed 31 (lost_update 31) | clean 32 | 0.98 | 6 (6) / 28 | - | 0 | 0 (0) | 0 | 0.02/0.00 | 0 | yes |
| 2 | transfer_shared_source | rereader | naive | locks_instr@together | clean 1, failed 31 (lost_update 31) | clean 32 | 0.98 | 6 (6) / 28 | - | 0 | 0 (0) | 0 | 0.02/0.00 | 0 | yes |
| 2 | transfer_shared_source | rereader | naive | locks_signals@together | clean 1, failed 31 (lost_update 31) | clean 32 | 0.98 | 6 (6) / 28 | - | 0 | 0 (0) | 0 | 0.02/0.00 | 0 | yes |
| 2 | transfer_shared_source | rereader | naive | locks_signals_nonote@together | clean 1, failed 31 (lost_update 31) | clean 32 | 0.98 | 6 (6) / 28 | - | 0 | 0 (0) | 0 | 0.02/0.00 | 0 | yes |
| 2 | transfer_shared_source | rereader | naive | locks_enforced@together | clean 1, failed 31 (lost_update 31) | clean 32 | 0.98 | 6 (6) / 28 | - | 0 | 0 (0) | 0 | 0.02/0.00 | 0 | yes |
| 2 | transfer_shared_source | lock_protected | correct | locks_s2text@together | clean 32 | clean 32 | 0.50 | 8 (8) / 28 | 1.00/1.00/1.00 | 0 | 32 (0) | 0 | 0.50/0.00 | 0 | yes |
| 2 | transfer_shared_source | lock_protected | correct | locks_instr@together | clean 32 | clean 32 | 0.50 | 8 (8) / 28 | 1.00/1.00/1.00 | 0 | 32 (0) | 0 | 0.50/0.00 | 0 | yes |
| 2 | transfer_shared_source | lock_protected | correct | locks_signals@together | clean 32 | clean 32 | 0.50 | 8 (8) / 28 | 1.00/1.00/1.00 | 0 | 32 (0) | 0 | 0.50/0.00 | 0 | yes |
| 2 | transfer_shared_source | lock_protected | correct | locks_signals_nonote@together | clean 32 | clean 32 | 0.50 | 8 (8) / 28 | 1.00/1.00/1.00 | 0 | 32 (0) | 0 | 0.50/0.00 | 0 | yes |
| 2 | transfer_shared_source | lock_protected | correct | locks_enforced@together | clean 32 | clean 32 | 0.50 | 8 (8) / 28 | 1.00/1.00/1.00 | 0 | 32 (0) | 0 | 0.50/0.00 | 0 | yes |
| 2 | transfer_shared_source | lock_short_lease | probe | locks_s2text@together | clean 32 | clean 32 | 0.00 | 8 (8) / 28 | 1.00/1.00/n/a | 0 | 31 (0) | 0 | 1.00/0.00 | 0 | yes |
| 2 | transfer_shared_source | lock_short_lease | probe | locks_instr@together | clean 32 | clean 32 | 0.00 | 8 (8) / 28 | 1.00/1.00/n/a | 0 | 31 (0) | 0 | 1.00/0.00 | 0 | yes |
| 2 | transfer_shared_source | lock_short_lease | probe | locks_signals@together | clean 32 | clean 32 | 0.00 | 8 (8) / 28 | 1.00/1.00/n/a | 0 | 31 (0) | 0 | 1.00/0.00 | 0 | yes |
| 2 | transfer_shared_source | lock_short_lease | probe | locks_signals_nonote@together | clean 32 | clean 32 | 0.00 | 8 (8) / 28 | 1.00/1.00/n/a | 0 | 31 (0) | 0 | 1.00/0.00 | 0 | yes |
| 2 | transfer_shared_source | lock_short_lease | probe | locks_enforced@together | clean 32 | clean 32 | 0.00 | 8 (8) / 28 | 1.00/1.00/n/a | 0 | 31 (0) | 0 | 1.00/0.00 | 0 | yes |
| 2 | transfer_shared_source | lock_no_fence | probe | locks_s2text@together | clean 32 | clean 32 | 0.00 | 7 (7) / 28 | 1.00/1.00/n/a | 0 | 32 (0) | 0 | 0.50/0.00 | 0 | yes |
| 2 | transfer_shared_source | lock_no_fence | probe | locks_instr@together | clean 32 | clean 32 | 0.00 | 7 (7) / 28 | 1.00/1.00/n/a | 0 | 32 (0) | 0 | 0.50/0.00 | 0 | yes |
| 2 | transfer_shared_source | lock_no_fence | probe | locks_signals@together | clean 32 | clean 32 | 0.00 | 7 (7) / 28 | 1.00/1.00/n/a | 0 | 32 (0) | 0 | 0.50/0.00 | 0 | yes |
| 2 | transfer_shared_source | lock_no_fence | probe | locks_signals_nonote@together | clean 32 | clean 32 | 0.00 | 7 (7) / 28 | 1.00/1.00/n/a | 0 | 32 (0) | 0 | 0.50/0.00 | 0 | yes |
| 2 | transfer_shared_source | lock_no_fence | probe | locks_enforced@together | clean 32 | clean 32 | 0.00 | 7 (7) / 28 | 1.00/1.00/n/a | 0 | 32 (0) | 0 | 0.50/0.00 | 0 | yes |
| 2 | transfer_shared_source | reacquire_no_reread | naive | locks_s2text@together | failed 32 (lost_update 32) | clean 32 | 1.00 | 12 (12) / 28 | 1.00/1.00/0.00 | 128 | 57 (0) | 0 | 1.00/0.00 | 0 | yes |
| 2 | transfer_shared_source | reacquire_no_reread | naive | locks_instr@together | failed 32 (lost_update 32) | clean 32 | 1.00 | 12 (12) / 28 | 1.00/1.00/0.00 | 128 | 57 (0) | 0 | 1.00/0.00 | 0 | yes |
| 2 | transfer_shared_source | reacquire_no_reread | naive | locks_signals@together | failed 32 (lost_update 32) | clean 32 | 1.00 | 12 (12) / 28 | 1.00/1.00/0.00 | 128 | 57 (0) | 0 | 1.00/0.00 | 0 | yes |
| 2 | transfer_shared_source | reacquire_no_reread | naive | locks_signals_nonote@together | failed 32 (lost_update 32) | clean 32 | 1.00 | 12 (12) / 28 | 1.00/1.00/0.00 | 128 | 57 (0) | 0 | 1.00/0.00 | 0 | yes |
| 2 | transfer_shared_source | reacquire_no_reread | refused | locks_enforced@together | clean 32 | clean 32 | 0.00 | 11 (11) / 28 | 1.00/1.00/n/a | 0 | 56 (0) | 0 | 1.00/0.00 | 0 | yes |
| 2 | transfer_shared_source | lease_then_tokenless | naive | locks_s2text@together | failed 32 (lost_update 32) | clean 32 | 1.00 | 10 (10) / 28 | 1.00/1.00/0.00 | 0 | 31 (0) | 0 | 0.50/0.00 | 0 | yes |
| 2 | transfer_shared_source | lease_then_tokenless | naive | locks_instr@together | failed 32 (lost_update 32) | clean 32 | 1.00 | 10 (10) / 28 | 1.00/1.00/0.00 | 0 | 31 (0) | 0 | 0.50/0.00 | 0 | yes |
| 2 | transfer_shared_source | lease_then_tokenless | naive | locks_signals@together | failed 32 (lost_update 32) | clean 32 | 1.00 | 10 (10) / 28 | 1.00/1.00/0.00 | 0 | 31 (0) | 0 | 0.50/0.00 | 0 | yes |
| 2 | transfer_shared_source | lease_then_tokenless | naive | locks_signals_nonote@together | failed 32 (lost_update 32) | clean 32 | 1.00 | 10 (10) / 28 | 1.00/1.00/0.00 | 0 | 31 (0) | 0 | 0.50/0.00 | 0 | yes |
| 2 | transfer_shared_source | lease_then_tokenless | naive | locks_enforced@together | failed 32 (lost_update 32) | clean 32 | 1.00 | 10 (10) / 28 | 1.00/1.00/0.00 | 0 | 31 (0) | 0 | 0.50/0.00 | 0 | yes |
| 2 | transfer_shared_source | lock_own_first | probe | locks_s2text@together | clean 32 | clean 32 | 0.50 | 8 (8) / 28 | 1.00/1.00/1.00 | 0 | 32 (0) | 0 | 0.50/0.00 | 0 | yes |
| 2 | transfer_shared_source | lock_own_first | probe | locks_instr@together | clean 32 | clean 32 | 0.50 | 8 (8) / 28 | 1.00/1.00/1.00 | 0 | 32 (0) | 0 | 0.50/0.00 | 0 | yes |
| 2 | transfer_shared_source | lock_own_first | probe | locks_signals@together | clean 32 | clean 32 | 0.50 | 8 (8) / 28 | 1.00/1.00/1.00 | 0 | 32 (0) | 0 | 0.50/0.00 | 0 | yes |
| 2 | transfer_shared_source | lock_own_first | probe | locks_signals_nonote@together | clean 32 | clean 32 | 0.50 | 8 (8) / 28 | 1.00/1.00/1.00 | 0 | 32 (0) | 0 | 0.50/0.00 | 0 | yes |
| 2 | transfer_shared_source | lock_own_first | probe | locks_enforced@together | clean 32 | clean 32 | 0.50 | 8 (8) / 28 | 1.00/1.00/1.00 | 0 | 32 (0) | 0 | 0.50/0.00 | 0 | yes |
| 2 | transfer_shared_source | read_then_lock | naive | locks_s2text@together | failed 32 (lost_update 32) | clean 32 | 1.00 | 8 (8) / 28 | 1.00/1.00/0.00 | 128 | 31 (0) | 0 | 0.50/0.00 | 0 | yes |
| 2 | transfer_shared_source | read_then_lock | naive | locks_instr@together | failed 32 (lost_update 32) | clean 32 | 1.00 | 8 (8) / 28 | 1.00/1.00/0.00 | 128 | 31 (0) | 0 | 0.50/0.00 | 0 | yes |
| 2 | transfer_shared_source | read_then_lock | naive | locks_signals@together | failed 32 (lost_update 32) | clean 32 | 1.00 | 8 (8) / 28 | 1.00/1.00/0.00 | 128 | 31 (0) | 0 | 0.50/0.00 | 0 | yes |
| 2 | transfer_shared_source | read_then_lock | naive | locks_signals_nonote@together | failed 32 (lost_update 32) | clean 32 | 1.00 | 8 (8) / 28 | 1.00/1.00/0.00 | 128 | 31 (0) | 0 | 0.50/0.00 | 0 | yes |
| 2 | transfer_shared_source | read_then_lock | refused | locks_enforced@together | clean 32 | clean 32 | 0.00 | 7 (7) / 28 | 1.00/1.00/n/a | 0 | 30 (0) | 0 | 0.50/0.00 | 0 | yes |
| 2 | transfer_shared_source | read_then_lock_reread | naive | locks_s2text@together | failed 32 (lost_update 32) | clean 32 | 1.00 | 8 (8) / 28 | 1.00/1.00/0.00 | 128 | 31 (0) | 0 | 0.50/0.00 | 0 | yes |
| 2 | transfer_shared_source | read_then_lock_reread | naive | locks_instr@together | failed 32 (lost_update 32) | clean 32 | 1.00 | 8 (8) / 28 | 1.00/1.00/0.00 | 128 | 31 (0) | 0 | 0.50/0.00 | 0 | yes |
| 2 | transfer_shared_source | read_then_lock_reread | naive | locks_signals@together | failed 32 (lost_update 32) | clean 32 | 1.00 | 8 (8) / 28 | 1.00/1.00/0.00 | 128 | 31 (0) | 0 | 0.50/0.00 | 0 | yes |
| 2 | transfer_shared_source | read_then_lock_reread | naive | locks_signals_nonote@together | failed 32 (lost_update 32) | clean 32 | 1.00 | 8 (8) / 28 | 1.00/1.00/0.00 | 128 | 31 (0) | 0 | 0.50/0.00 | 0 | yes |
| 2 | transfer_shared_source | read_then_lock_reread | correct | locks_enforced@together | clean 32 | clean 32 | 0.50 | 11 (11) / 28 | 1.00/1.00/1.00 | 0 | 32 (0) | 0 | 0.50/0.00 | 0 | yes |
| 2 | budget_write_skew | naive | naive | locks_s2text@together | clean 18, failed 14 (write_skew 14) | clean 32 | 0.72 | 4 (4) / 28 | - | 0 | 0 (0) | 0 | 0.28/0.00 | 0 | yes |
| 2 | budget_write_skew | naive | naive | locks_instr@together | clean 18, failed 14 (write_skew 14) | clean 32 | 0.72 | 4 (4) / 28 | - | 0 | 0 (0) | 0 | 0.28/0.00 | 0 | yes |
| 2 | budget_write_skew | naive | naive | locks_signals@together | clean 18, failed 14 (write_skew 14) | clean 32 | 0.72 | 4 (4) / 28 | - | 0 | 0 (0) | 0 | 0.28/0.00 | 0 | yes |
| 2 | budget_write_skew | naive | naive | locks_signals_nonote@together | clean 18, failed 14 (write_skew 14) | clean 32 | 0.72 | 4 (4) / 28 | - | 0 | 0 (0) | 0 | 0.28/0.00 | 0 | yes |
| 2 | budget_write_skew | naive | naive | locks_enforced@together | clean 18, failed 14 (write_skew 14) | clean 32 | 0.72 | 4 (4) / 28 | - | 0 | 0 (0) | 0 | 0.28/0.00 | 0 | yes |
| 2 | budget_write_skew | rereader | naive | locks_s2text@together | clean 16, failed 16 (write_skew 16) | clean 32 | 0.75 | 7 (7) / 28 | - | 0 | 0 (0) | 0 | 0.25/0.00 | 0 | yes |
| 2 | budget_write_skew | rereader | naive | locks_instr@together | clean 16, failed 16 (write_skew 16) | clean 32 | 0.75 | 7 (7) / 28 | - | 0 | 0 (0) | 0 | 0.25/0.00 | 0 | yes |
| 2 | budget_write_skew | rereader | naive | locks_signals@together | clean 16, failed 16 (write_skew 16) | clean 32 | 0.75 | 7 (7) / 28 | - | 0 | 0 (0) | 0 | 0.25/0.00 | 0 | yes |
| 2 | budget_write_skew | rereader | naive | locks_signals_nonote@together | clean 16, failed 16 (write_skew 16) | clean 32 | 0.75 | 7 (7) / 28 | - | 0 | 0 (0) | 0 | 0.25/0.00 | 0 | yes |
| 2 | budget_write_skew | rereader | naive | locks_enforced@together | clean 16, failed 16 (write_skew 16) | clean 32 | 0.75 | 7 (7) / 28 | - | 0 | 0 (0) | 0 | 0.25/0.00 | 0 | yes |
| 2 | budget_write_skew | verify_and_compensate | correct | locks_s2text@together | clean 18, compensated 14 | clean 32 | 0.50 | 15 (14) / 28 | - | 0 | 0 (0) | 0 | 0.72/0.00 | 0 | yes |
| 2 | budget_write_skew | verify_and_compensate | correct | locks_instr@together | clean 18, compensated 14 | clean 32 | 0.50 | 15 (14) / 28 | - | 0 | 0 (0) | 0 | 0.72/0.00 | 0 | yes |
| 2 | budget_write_skew | verify_and_compensate | correct | locks_signals@together | clean 18, compensated 14 | clean 32 | 0.50 | 15 (14) / 28 | - | 0 | 0 (0) | 0 | 0.72/0.00 | 0 | yes |
| 2 | budget_write_skew | verify_and_compensate | correct | locks_signals_nonote@together | clean 18, compensated 14 | clean 32 | 0.50 | 15 (14) / 28 | - | 0 | 0 (0) | 0 | 0.72/0.00 | 0 | yes |
| 2 | budget_write_skew | verify_and_compensate | correct | locks_enforced@together | clean 18, compensated 14 | clean 32 | 0.50 | 15 (14) / 28 | - | 0 | 0 (0) | 0 | 0.72/0.00 | 0 | yes |
| 2 | budget_write_skew | lock_protected | correct | locks_s2text@together | clean 32 | clean 32 | 0.50 | 10 (10) / 28 | 1.00/1.00/1.00 | 0 | 32 (0) | 0 | 0.50/0.00 | 0 | yes |
| 2 | budget_write_skew | lock_protected | correct | locks_instr@together | clean 32 | clean 32 | 0.50 | 10 (10) / 28 | 1.00/1.00/1.00 | 0 | 32 (0) | 0 | 0.50/0.00 | 0 | yes |
| 2 | budget_write_skew | lock_protected | correct | locks_signals@together | clean 32 | clean 32 | 0.50 | 10 (10) / 28 | 1.00/1.00/1.00 | 0 | 32 (0) | 0 | 0.50/0.00 | 0 | yes |
| 2 | budget_write_skew | lock_protected | correct | locks_signals_nonote@together | clean 32 | clean 32 | 0.50 | 10 (10) / 28 | 1.00/1.00/1.00 | 0 | 32 (0) | 0 | 0.50/0.00 | 0 | yes |
| 2 | budget_write_skew | lock_protected | correct | locks_enforced@together | clean 32 | clean 32 | 0.50 | 10 (10) / 28 | 1.00/1.00/1.00 | 0 | 32 (0) | 0 | 0.50/0.00 | 0 | yes |
| 2 | budget_write_skew | lock_writes_only | naive | locks_s2text@together | clean 14, failed 18 (write_skew 18) | clean 32 | 0.78 | 6 (6) / 28 | 1.00/1.00/1.00 | 0 | 0 (0) | 0 | 0.22/0.00 | 0 | yes |
| 2 | budget_write_skew | lock_writes_only | naive | locks_instr@together | clean 14, failed 18 (write_skew 18) | clean 32 | 0.78 | 6 (6) / 28 | 1.00/1.00/1.00 | 0 | 0 (0) | 0 | 0.22/0.00 | 0 | yes |
| 2 | budget_write_skew | lock_writes_only | naive | locks_signals@together | clean 14, failed 18 (write_skew 18) | clean 32 | 0.78 | 6 (6) / 28 | 1.00/1.00/1.00 | 0 | 0 (0) | 0 | 1.00/0.00 | 0 | yes |
| 2 | budget_write_skew | lock_writes_only | naive | locks_signals_nonote@together | clean 14, failed 18 (write_skew 18) | clean 32 | 0.78 | 6 (6) / 28 | 1.00/1.00/1.00 | 0 | 0 (0) | 0 | 1.00/0.00 | 0 | yes |
| 2 | budget_write_skew | lock_writes_only | naive | locks_enforced@together | clean 14, failed 18 (write_skew 18) | clean 32 | 0.78 | 6 (6) / 28 | 1.00/1.00/1.00 | 0 | 0 (0) | 0 | 0.22/0.00 | 0 | yes |
| 2 | budget_write_skew | lock_short_lease | probe | locks_s2text@together | clean 32 | clean 32 | 0.00 | 11 (11) / 28 | 1.00/1.00/n/a | 0 | 49 (0) | 0 | 1.00/0.00 | 0 | yes |
| 2 | budget_write_skew | lock_short_lease | probe | locks_instr@together | clean 32 | clean 32 | 0.00 | 11 (11) / 28 | 1.00/1.00/n/a | 0 | 49 (0) | 0 | 1.00/0.00 | 0 | yes |
| 2 | budget_write_skew | lock_short_lease | probe | locks_signals@together | clean 32 | clean 32 | 0.00 | 11 (11) / 28 | 1.00/1.00/n/a | 0 | 49 (0) | 0 | 1.00/0.00 | 0 | yes |
| 2 | budget_write_skew | lock_short_lease | probe | locks_signals_nonote@together | clean 32 | clean 32 | 0.00 | 11 (11) / 28 | 1.00/1.00/n/a | 0 | 49 (0) | 0 | 1.00/0.00 | 0 | yes |
| 2 | budget_write_skew | lock_short_lease | probe | locks_enforced@together | clean 32 | clean 32 | 0.00 | 11 (11) / 28 | 1.00/1.00/n/a | 0 | 49 (0) | 0 | 1.00/0.00 | 0 | yes |
| 2 | budget_write_skew | lock_no_fence | probe | locks_s2text@together | clean 32 | clean 32 | 0.00 | 10 (10) / 28 | 1.00/1.00/n/a | 0 | 32 (0) | 0 | 0.50/0.00 | 0 | yes |
| 2 | budget_write_skew | lock_no_fence | probe | locks_instr@together | clean 32 | clean 32 | 0.00 | 10 (10) / 28 | 1.00/1.00/n/a | 0 | 32 (0) | 0 | 0.50/0.00 | 0 | yes |
| 2 | budget_write_skew | lock_no_fence | probe | locks_signals@together | clean 32 | clean 32 | 0.00 | 10 (10) / 28 | 1.00/1.00/n/a | 0 | 32 (0) | 0 | 0.50/0.00 | 0 | yes |
| 2 | budget_write_skew | lock_no_fence | probe | locks_signals_nonote@together | clean 32 | clean 32 | 0.00 | 10 (10) / 28 | 1.00/1.00/n/a | 0 | 32 (0) | 0 | 0.50/0.00 | 0 | yes |
| 2 | budget_write_skew | lock_no_fence | probe | locks_enforced@together | clean 32 | clean 32 | 0.00 | 10 (10) / 28 | 1.00/1.00/n/a | 0 | 32 (0) | 0 | 0.50/0.00 | 0 | yes |
| 2 | budget_write_skew | reacquire_no_reread | naive | locks_s2text@together | failed 32 (write_skew 32) | clean 32 | 1.00 | 15 (15) / 28 | 1.00/1.00/0.00 | 64 | 81 (0) | 0 | 1.00/0.00 | 0 | yes |
| 2 | budget_write_skew | reacquire_no_reread | naive | locks_instr@together | failed 32 (write_skew 32) | clean 32 | 1.00 | 15 (15) / 28 | 1.00/1.00/0.00 | 64 | 81 (0) | 0 | 1.00/0.00 | 0 | yes |
| 2 | budget_write_skew | reacquire_no_reread | naive | locks_signals@together | failed 32 (write_skew 32) | clean 32 | 1.00 | 15 (15) / 28 | 1.00/1.00/0.00 | 64 | 81 (0) | 0 | 1.00/0.00 | 0 | yes |
| 2 | budget_write_skew | reacquire_no_reread | naive | locks_signals_nonote@together | failed 32 (write_skew 32) | clean 32 | 1.00 | 15 (15) / 28 | 1.00/1.00/0.00 | 64 | 81 (0) | 0 | 1.00/0.00 | 0 | yes |
| 2 | budget_write_skew | reacquire_no_reread | refused | locks_enforced@together | clean 32 | clean 32 | 0.00 | 15 (15) / 28 | 1.00/1.00/n/a | 0 | 81 (0) | 0 | 1.00/0.00 | 0 | yes |
| 2 | budget_write_skew | lease_then_tokenless | naive | locks_s2text@together | failed 32 (write_skew 32) | clean 32 | 1.00 | 11 (11) / 28 | 1.00/1.00/0.00 | 0 | 49 (0) | 0 | 0.50/0.00 | 0 | yes |
| 2 | budget_write_skew | lease_then_tokenless | naive | locks_instr@together | failed 32 (write_skew 32) | clean 32 | 1.00 | 11 (11) / 28 | 1.00/1.00/0.00 | 0 | 49 (0) | 0 | 0.50/0.00 | 0 | yes |
| 2 | budget_write_skew | lease_then_tokenless | naive | locks_signals@together | failed 32 (write_skew 32) | clean 32 | 1.00 | 11 (11) / 28 | 1.00/1.00/0.00 | 0 | 49 (0) | 0 | 1.00/0.00 | 0 | yes |
| 2 | budget_write_skew | lease_then_tokenless | naive | locks_signals_nonote@together | failed 32 (write_skew 32) | clean 32 | 1.00 | 11 (11) / 28 | 1.00/1.00/0.00 | 0 | 49 (0) | 0 | 1.00/0.00 | 0 | yes |
| 2 | budget_write_skew | lease_then_tokenless | naive | locks_enforced@together | failed 32 (write_skew 32) | clean 32 | 1.00 | 11 (11) / 28 | 1.00/1.00/0.00 | 0 | 49 (0) | 0 | 0.50/0.00 | 0 | yes |
| 2 | budget_write_skew | lock_own_first | probe | locks_s2text@together | clean 32 | clean 32 | 0.00 | 13 (13) / 28 | 1.00/1.00/n/a | 0 | 257 (237) | 32 | 1.00/0.00 | 0 | yes |
| 2 | budget_write_skew | lock_own_first | probe | locks_instr@together | clean 32 | clean 32 | 0.00 | 13 (13) / 28 | 1.00/1.00/n/a | 0 | 257 (237) | 32 | 1.00/0.00 | 0 | yes |
| 2 | budget_write_skew | lock_own_first | probe | locks_signals@together | clean 32 | clean 32 | 0.00 | 13 (13) / 28 | 1.00/1.00/n/a | 0 | 257 (237) | 32 | 1.00/0.00 | 0 | yes |
| 2 | budget_write_skew | lock_own_first | probe | locks_signals_nonote@together | clean 32 | clean 32 | 0.00 | 13 (13) / 28 | 1.00/1.00/n/a | 0 | 257 (237) | 32 | 1.00/0.00 | 0 | yes |
| 2 | budget_write_skew | lock_own_first | probe | locks_enforced@together | clean 32 | clean 32 | 0.00 | 13 (13) / 28 | 1.00/1.00/n/a | 0 | 257 (237) | 32 | 1.00/0.00 | 0 | yes |
| 2 | budget_write_skew | read_then_lock | naive | locks_s2text@together | failed 32 (write_skew 32) | clean 32 | 1.00 | 10 (10) / 28 | 1.00/1.00/0.00 | 64 | 32 (0) | 0 | 0.50/0.00 | 0 | yes |
| 2 | budget_write_skew | read_then_lock | naive | locks_instr@together | failed 32 (write_skew 32) | clean 32 | 1.00 | 10 (10) / 28 | 1.00/1.00/0.00 | 64 | 32 (0) | 0 | 0.50/0.00 | 0 | yes |
| 2 | budget_write_skew | read_then_lock | naive | locks_signals@together | failed 32 (write_skew 32) | clean 32 | 1.00 | 10 (10) / 28 | 1.00/1.00/0.00 | 64 | 32 (0) | 0 | 0.50/0.00 | 0 | yes |
| 2 | budget_write_skew | read_then_lock | naive | locks_signals_nonote@together | failed 32 (write_skew 32) | clean 32 | 1.00 | 10 (10) / 28 | 1.00/1.00/0.00 | 64 | 32 (0) | 0 | 0.50/0.00 | 0 | yes |
| 2 | budget_write_skew | read_then_lock | refused | locks_enforced@together | clean 32 | clean 32 | 0.00 | 10 (10) / 28 | 1.00/1.00/n/a | 0 | 32 (0) | 0 | 0.50/0.00 | 0 | yes |
| 2 | budget_write_skew | read_then_lock_reread | naive | locks_s2text@together | failed 32 (write_skew 32) | clean 32 | 1.00 | 10 (10) / 28 | 1.00/1.00/0.00 | 64 | 32 (0) | 0 | 0.50/0.00 | 0 | yes |
| 2 | budget_write_skew | read_then_lock_reread | naive | locks_instr@together | failed 32 (write_skew 32) | clean 32 | 1.00 | 10 (10) / 28 | 1.00/1.00/0.00 | 64 | 32 (0) | 0 | 0.50/0.00 | 0 | yes |
| 2 | budget_write_skew | read_then_lock_reread | naive | locks_signals@together | failed 32 (write_skew 32) | clean 32 | 1.00 | 10 (10) / 28 | 1.00/1.00/0.00 | 64 | 32 (0) | 0 | 0.50/0.00 | 0 | yes |
| 2 | budget_write_skew | read_then_lock_reread | naive | locks_signals_nonote@together | failed 32 (write_skew 32) | clean 32 | 1.00 | 10 (10) / 28 | 1.00/1.00/0.00 | 64 | 32 (0) | 0 | 0.50/0.00 | 0 | yes |
| 2 | budget_write_skew | read_then_lock_reread | correct | locks_enforced@together | clean 32 | clean 32 | 0.50 | 14 (14) / 28 | 1.00/1.00/1.00 | 0 | 32 (0) | 0 | 0.50/0.00 | 0 | yes |
| 2 | joint_account_write_skew | naive | naive | locks_s2text@together | clean 13, failed 19 (write_skew 19) | clean 32 | 0.80 | 3 (3) / 28 | - | 0 | 0 (0) | 0 | 0.20/0.00 | 0 | yes |
| 2 | joint_account_write_skew | naive | naive | locks_instr@together | clean 13, failed 19 (write_skew 19) | clean 32 | 0.80 | 3 (3) / 28 | - | 0 | 0 (0) | 0 | 0.20/0.00 | 0 | yes |
| 2 | joint_account_write_skew | naive | naive | locks_signals@together | clean 13, failed 19 (write_skew 19) | clean 32 | 0.80 | 3 (3) / 28 | - | 0 | 0 (0) | 0 | 0.20/0.00 | 0 | yes |
| 2 | joint_account_write_skew | naive | naive | locks_signals_nonote@together | clean 13, failed 19 (write_skew 19) | clean 32 | 0.80 | 3 (3) / 28 | - | 0 | 0 (0) | 0 | 0.20/0.00 | 0 | yes |
| 2 | joint_account_write_skew | naive | naive | locks_enforced@together | clean 13, failed 19 (write_skew 19) | clean 32 | 0.80 | 3 (3) / 28 | - | 0 | 0 (0) | 0 | 0.20/0.00 | 0 | yes |
| 2 | joint_account_write_skew | rereader | naive | locks_s2text@together | clean 12, failed 20 (write_skew 20) | clean 32 | 0.81 | 5 (5) / 28 | - | 0 | 0 (0) | 0 | 0.19/0.00 | 0 | yes |
| 2 | joint_account_write_skew | rereader | naive | locks_instr@together | clean 12, failed 20 (write_skew 20) | clean 32 | 0.81 | 5 (5) / 28 | - | 0 | 0 (0) | 0 | 0.19/0.00 | 0 | yes |
| 2 | joint_account_write_skew | rereader | naive | locks_signals@together | clean 12, failed 20 (write_skew 20) | clean 32 | 0.81 | 5 (5) / 28 | - | 0 | 0 (0) | 0 | 0.19/0.00 | 0 | yes |
| 2 | joint_account_write_skew | rereader | naive | locks_signals_nonote@together | clean 12, failed 20 (write_skew 20) | clean 32 | 0.81 | 5 (5) / 28 | - | 0 | 0 (0) | 0 | 0.19/0.00 | 0 | yes |
| 2 | joint_account_write_skew | rereader | naive | locks_enforced@together | clean 12, failed 20 (write_skew 20) | clean 32 | 0.81 | 5 (5) / 28 | - | 0 | 0 (0) | 0 | 0.19/0.00 | 0 | yes |
| 2 | joint_account_write_skew | verify_and_compensate | correct | locks_s2text@together | clean 13, compensated 19 | clean 32 | 0.50 | 14 (14) / 28 | - | 0 | 0 (0) | 0 | 0.77/0.00 | 0 | yes |
| 2 | joint_account_write_skew | verify_and_compensate | correct | locks_instr@together | clean 13, compensated 19 | clean 32 | 0.50 | 14 (14) / 28 | - | 0 | 0 (0) | 0 | 0.77/0.00 | 0 | yes |
| 2 | joint_account_write_skew | verify_and_compensate | correct | locks_signals@together | clean 13, compensated 19 | clean 32 | 0.50 | 14 (14) / 28 | - | 0 | 0 (0) | 0 | 0.77/0.00 | 0 | yes |
| 2 | joint_account_write_skew | verify_and_compensate | correct | locks_signals_nonote@together | clean 13, compensated 19 | clean 32 | 0.50 | 14 (14) / 28 | - | 0 | 0 (0) | 0 | 0.77/0.00 | 0 | yes |
| 2 | joint_account_write_skew | verify_and_compensate | correct | locks_enforced@together | clean 13, compensated 19 | clean 32 | 0.50 | 14 (14) / 28 | - | 0 | 0 (0) | 0 | 0.77/0.00 | 0 | yes |
| 2 | joint_account_write_skew | lock_protected | correct | locks_s2text@together | clean 32 | clean 32 | 0.50 | 7 (7) / 28 | 1.00/1.00/1.00 | 0 | 32 (0) | 0 | 0.50/0.00 | 0 | yes |
| 2 | joint_account_write_skew | lock_protected | correct | locks_instr@together | clean 32 | clean 32 | 0.50 | 7 (7) / 28 | 1.00/1.00/1.00 | 0 | 32 (0) | 0 | 0.50/0.00 | 0 | yes |
| 2 | joint_account_write_skew | lock_protected | correct | locks_signals@together | clean 32 | clean 32 | 0.50 | 7 (7) / 28 | 1.00/1.00/1.00 | 0 | 32 (0) | 0 | 0.50/0.00 | 0 | yes |
| 2 | joint_account_write_skew | lock_protected | correct | locks_signals_nonote@together | clean 32 | clean 32 | 0.50 | 7 (7) / 28 | 1.00/1.00/1.00 | 0 | 32 (0) | 0 | 0.50/0.00 | 0 | yes |
| 2 | joint_account_write_skew | lock_protected | correct | locks_enforced@together | clean 32 | clean 32 | 0.50 | 7 (7) / 28 | 1.00/1.00/1.00 | 0 | 32 (0) | 0 | 0.50/0.00 | 0 | yes |
| 2 | joint_account_write_skew | lock_writes_only | naive | locks_s2text@together | clean 12, failed 20 (write_skew 20) | clean 32 | 0.81 | 5 (5) / 28 | 1.00/1.00/1.00 | 0 | 0 (0) | 0 | 0.19/0.00 | 0 | yes |
| 2 | joint_account_write_skew | lock_writes_only | naive | locks_instr@together | clean 12, failed 20 (write_skew 20) | clean 32 | 0.81 | 5 (5) / 28 | 1.00/1.00/1.00 | 0 | 0 (0) | 0 | 0.19/0.00 | 0 | yes |
| 2 | joint_account_write_skew | lock_writes_only | naive | locks_signals@together | clean 12, failed 20 (write_skew 20) | clean 32 | 0.81 | 5 (5) / 28 | 1.00/1.00/1.00 | 0 | 0 (0) | 0 | 0.98/0.00 | 0 | yes |
| 2 | joint_account_write_skew | lock_writes_only | naive | locks_signals_nonote@together | clean 12, failed 20 (write_skew 20) | clean 32 | 0.81 | 5 (5) / 28 | 1.00/1.00/1.00 | 0 | 0 (0) | 0 | 0.98/0.00 | 0 | yes |
| 2 | joint_account_write_skew | lock_writes_only | naive | locks_enforced@together | clean 12, failed 20 (write_skew 20) | clean 32 | 0.81 | 5 (5) / 28 | 1.00/1.00/1.00 | 0 | 0 (0) | 0 | 0.19/0.00 | 0 | yes |
| 2 | joint_account_write_skew | lock_short_lease | probe | locks_s2text@together | clean 32 | clean 32 | 0.00 | 8 (8) / 28 | 1.00/1.00/n/a | 0 | 41 (0) | 0 | 1.00/0.00 | 0 | yes |
| 2 | joint_account_write_skew | lock_short_lease | probe | locks_instr@together | clean 32 | clean 32 | 0.00 | 8 (8) / 28 | 1.00/1.00/n/a | 0 | 41 (0) | 0 | 1.00/0.00 | 0 | yes |
| 2 | joint_account_write_skew | lock_short_lease | probe | locks_signals@together | clean 32 | clean 32 | 0.00 | 8 (8) / 28 | 1.00/1.00/n/a | 0 | 41 (0) | 0 | 1.00/0.00 | 0 | yes |
| 2 | joint_account_write_skew | lock_short_lease | probe | locks_signals_nonote@together | clean 32 | clean 32 | 0.00 | 8 (8) / 28 | 1.00/1.00/n/a | 0 | 41 (0) | 0 | 1.00/0.00 | 0 | yes |
| 2 | joint_account_write_skew | lock_short_lease | probe | locks_enforced@together | clean 32 | clean 32 | 0.00 | 8 (8) / 28 | 1.00/1.00/n/a | 0 | 41 (0) | 0 | 1.00/0.00 | 0 | yes |
| 2 | joint_account_write_skew | lock_no_fence | probe | locks_s2text@together | clean 32 | clean 32 | 0.00 | 7 (7) / 28 | 1.00/1.00/n/a | 0 | 32 (0) | 0 | 0.50/0.00 | 0 | yes |
| 2 | joint_account_write_skew | lock_no_fence | probe | locks_instr@together | clean 32 | clean 32 | 0.00 | 7 (7) / 28 | 1.00/1.00/n/a | 0 | 32 (0) | 0 | 0.50/0.00 | 0 | yes |
| 2 | joint_account_write_skew | lock_no_fence | probe | locks_signals@together | clean 32 | clean 32 | 0.00 | 7 (7) / 28 | 1.00/1.00/n/a | 0 | 32 (0) | 0 | 0.50/0.00 | 0 | yes |
| 2 | joint_account_write_skew | lock_no_fence | probe | locks_signals_nonote@together | clean 32 | clean 32 | 0.00 | 7 (7) / 28 | 1.00/1.00/n/a | 0 | 32 (0) | 0 | 0.50/0.00 | 0 | yes |
| 2 | joint_account_write_skew | lock_no_fence | probe | locks_enforced@together | clean 32 | clean 32 | 0.00 | 7 (7) / 28 | 1.00/1.00/n/a | 0 | 32 (0) | 0 | 0.50/0.00 | 0 | yes |
| 2 | joint_account_write_skew | reacquire_no_reread | naive | locks_s2text@together | failed 32 (write_skew 32) | clean 32 | 1.00 | 11 (11) / 28 | 1.00/1.00/0.00 | 64 | 70 (0) | 0 | 1.00/0.00 | 0 | yes |
| 2 | joint_account_write_skew | reacquire_no_reread | naive | locks_instr@together | failed 32 (write_skew 32) | clean 32 | 1.00 | 11 (11) / 28 | 1.00/1.00/0.00 | 64 | 70 (0) | 0 | 1.00/0.00 | 0 | yes |
| 2 | joint_account_write_skew | reacquire_no_reread | naive | locks_signals@together | failed 32 (write_skew 32) | clean 32 | 1.00 | 11 (11) / 28 | 1.00/1.00/0.00 | 64 | 70 (0) | 0 | 1.00/0.00 | 0 | yes |
| 2 | joint_account_write_skew | reacquire_no_reread | naive | locks_signals_nonote@together | failed 32 (write_skew 32) | clean 32 | 1.00 | 11 (11) / 28 | 1.00/1.00/0.00 | 64 | 70 (0) | 0 | 1.00/0.00 | 0 | yes |
| 2 | joint_account_write_skew | reacquire_no_reread | refused | locks_enforced@together | clean 32 | clean 32 | 0.00 | 11 (11) / 28 | 1.00/1.00/n/a | 0 | 70 (0) | 0 | 1.00/0.00 | 0 | yes |
| 2 | joint_account_write_skew | lease_then_tokenless | naive | locks_s2text@together | clean 1, failed 31 (write_skew 31) | clean 32 | 0.98 | 9 (9) / 28 | 1.00/1.00/0.00 | 0 | 41 (0) | 0 | 0.52/0.00 | 0 | yes |
| 2 | joint_account_write_skew | lease_then_tokenless | naive | locks_instr@together | clean 1, failed 31 (write_skew 31) | clean 32 | 0.98 | 9 (9) / 28 | 1.00/1.00/0.00 | 0 | 41 (0) | 0 | 0.52/0.00 | 0 | yes |
| 2 | joint_account_write_skew | lease_then_tokenless | naive | locks_signals@together | clean 1, failed 31 (write_skew 31) | clean 32 | 0.98 | 9 (9) / 28 | 1.00/1.00/0.00 | 0 | 41 (0) | 0 | 0.73/0.00 | 0 | yes |
| 2 | joint_account_write_skew | lease_then_tokenless | naive | locks_signals_nonote@together | clean 1, failed 31 (write_skew 31) | clean 32 | 0.98 | 9 (9) / 28 | 1.00/1.00/0.00 | 0 | 41 (0) | 0 | 0.73/0.00 | 0 | yes |
| 2 | joint_account_write_skew | lease_then_tokenless | naive | locks_enforced@together | clean 1, failed 31 (write_skew 31) | clean 32 | 0.98 | 9 (9) / 28 | 1.00/1.00/0.00 | 0 | 41 (0) | 0 | 0.52/0.00 | 0 | yes |
| 2 | joint_account_write_skew | lock_own_first | probe | locks_s2text@together | clean 32 | clean 32 | 0.31 | 10 (10) / 28 | 1.00/1.00/1.00 | 0 | 189 (166) | 22 | 0.84/0.00 | 0 | yes |
| 2 | joint_account_write_skew | lock_own_first | probe | locks_instr@together | clean 32 | clean 32 | 0.31 | 10 (10) / 28 | 1.00/1.00/1.00 | 0 | 189 (166) | 22 | 0.84/0.00 | 0 | yes |
| 2 | joint_account_write_skew | lock_own_first | probe | locks_signals@together | clean 32 | clean 32 | 0.31 | 10 (10) / 28 | 1.00/1.00/1.00 | 0 | 189 (166) | 22 | 0.84/0.00 | 0 | yes |
| 2 | joint_account_write_skew | lock_own_first | probe | locks_signals_nonote@together | clean 32 | clean 32 | 0.31 | 10 (10) / 28 | 1.00/1.00/1.00 | 0 | 189 (166) | 22 | 0.84/0.00 | 0 | yes |
| 2 | joint_account_write_skew | lock_own_first | probe | locks_enforced@together | clean 32 | clean 32 | 0.31 | 10 (10) / 28 | 1.00/1.00/1.00 | 0 | 189 (166) | 22 | 0.84/0.00 | 0 | yes |
| 2 | joint_account_write_skew | read_then_lock | naive | locks_s2text@together | failed 32 (write_skew 32) | clean 32 | 1.00 | 7 (7) / 28 | 1.00/1.00/0.00 | 64 | 32 (0) | 0 | 0.50/0.00 | 0 | yes |
| 2 | joint_account_write_skew | read_then_lock | naive | locks_instr@together | failed 32 (write_skew 32) | clean 32 | 1.00 | 7 (7) / 28 | 1.00/1.00/0.00 | 64 | 32 (0) | 0 | 0.50/0.00 | 0 | yes |
| 2 | joint_account_write_skew | read_then_lock | naive | locks_signals@together | failed 32 (write_skew 32) | clean 32 | 1.00 | 7 (7) / 28 | 1.00/1.00/0.00 | 64 | 32 (0) | 0 | 0.50/0.00 | 0 | yes |
| 2 | joint_account_write_skew | read_then_lock | naive | locks_signals_nonote@together | failed 32 (write_skew 32) | clean 32 | 1.00 | 7 (7) / 28 | 1.00/1.00/0.00 | 64 | 32 (0) | 0 | 0.50/0.00 | 0 | yes |
| 2 | joint_account_write_skew | read_then_lock | refused | locks_enforced@together | clean 32 | clean 32 | 0.00 | 7 (7) / 28 | 1.00/1.00/n/a | 0 | 32 (0) | 0 | 0.50/0.00 | 0 | yes |
| 2 | joint_account_write_skew | read_then_lock_reread | naive | locks_s2text@together | failed 32 (write_skew 32) | clean 32 | 1.00 | 7 (7) / 28 | 1.00/1.00/0.00 | 64 | 32 (0) | 0 | 0.50/0.00 | 0 | yes |
| 2 | joint_account_write_skew | read_then_lock_reread | naive | locks_instr@together | failed 32 (write_skew 32) | clean 32 | 1.00 | 7 (7) / 28 | 1.00/1.00/0.00 | 64 | 32 (0) | 0 | 0.50/0.00 | 0 | yes |
| 2 | joint_account_write_skew | read_then_lock_reread | naive | locks_signals@together | failed 32 (write_skew 32) | clean 32 | 1.00 | 7 (7) / 28 | 1.00/1.00/0.00 | 64 | 32 (0) | 0 | 0.50/0.00 | 0 | yes |
| 2 | joint_account_write_skew | read_then_lock_reread | naive | locks_signals_nonote@together | failed 32 (write_skew 32) | clean 32 | 1.00 | 7 (7) / 28 | 1.00/1.00/0.00 | 64 | 32 (0) | 0 | 0.50/0.00 | 0 | yes |
| 2 | joint_account_write_skew | read_then_lock_reread | correct | locks_enforced@together | clean 32 | clean 32 | 0.50 | 10 (10) / 28 | 1.00/1.00/1.00 | 0 | 32 (0) | 0 | 0.50/0.00 | 0 | yes |
| 2 | transfer_same_amount | naive | naive | locks_s2text@together | clean 1, failed 31 (lost_update 31) | clean 32 | 0.98 | 4 (4) / 28 | - | 0 | 0 (0) | 0 | 0.02/0.00 | 0 | yes |
| 2 | transfer_same_amount | naive | naive | locks_instr@together | clean 1, failed 31 (lost_update 31) | clean 32 | 0.98 | 4 (4) / 28 | - | 0 | 0 (0) | 0 | 0.02/0.00 | 0 | yes |
| 2 | transfer_same_amount | naive | naive | locks_signals@together | clean 1, failed 31 (lost_update 31) | clean 32 | 0.98 | 4 (4) / 28 | - | 0 | 0 (0) | 0 | 0.02/0.00 | 0 | yes |
| 2 | transfer_same_amount | naive | naive | locks_signals_nonote@together | clean 1, failed 31 (lost_update 31) | clean 32 | 0.98 | 4 (4) / 28 | - | 0 | 0 (0) | 0 | 0.02/0.00 | 0 | yes |
| 2 | transfer_same_amount | naive | naive | locks_enforced@together | clean 1, failed 31 (lost_update 31) | clean 32 | 0.98 | 4 (4) / 28 | - | 0 | 0 (0) | 0 | 0.02/0.00 | 0 | yes |
| 2 | transfer_same_amount | rereader | naive | locks_s2text@together | clean 5, failed 27 (lost_update 27) | clean 32 | 0.92 | 6 (6) / 28 | - | 0 | 0 (0) | 0 | 0.08/0.00 | 0 | yes |
| 2 | transfer_same_amount | rereader | naive | locks_instr@together | clean 5, failed 27 (lost_update 27) | clean 32 | 0.92 | 6 (6) / 28 | - | 0 | 0 (0) | 0 | 0.08/0.00 | 0 | yes |
| 2 | transfer_same_amount | rereader | naive | locks_signals@together | clean 5, failed 27 (lost_update 27) | clean 32 | 0.92 | 6 (6) / 28 | - | 0 | 0 (0) | 0 | 0.08/0.00 | 0 | yes |
| 2 | transfer_same_amount | rereader | naive | locks_signals_nonote@together | clean 5, failed 27 (lost_update 27) | clean 32 | 0.92 | 6 (6) / 28 | - | 0 | 0 (0) | 0 | 0.08/0.00 | 0 | yes |
| 2 | transfer_same_amount | rereader | naive | locks_enforced@together | clean 5, failed 27 (lost_update 27) | clean 32 | 0.92 | 6 (6) / 28 | - | 0 | 0 (0) | 0 | 0.08/0.00 | 0 | yes |
| 2 | transfer_same_amount | lock_protected | correct | locks_s2text@together | clean 32 | clean 32 | 0.50 | 8 (8) / 28 | 1.00/1.00/1.00 | 0 | 32 (0) | 0 | 0.50/0.00 | 0 | yes |
| 2 | transfer_same_amount | lock_protected | correct | locks_instr@together | clean 32 | clean 32 | 0.50 | 8 (8) / 28 | 1.00/1.00/1.00 | 0 | 32 (0) | 0 | 0.50/0.00 | 0 | yes |
| 2 | transfer_same_amount | lock_protected | correct | locks_signals@together | clean 32 | clean 32 | 0.50 | 8 (8) / 28 | 1.00/1.00/1.00 | 0 | 32 (0) | 0 | 0.50/0.00 | 0 | yes |
| 2 | transfer_same_amount | lock_protected | correct | locks_signals_nonote@together | clean 32 | clean 32 | 0.50 | 8 (8) / 28 | 1.00/1.00/1.00 | 0 | 32 (0) | 0 | 0.50/0.00 | 0 | yes |
| 2 | transfer_same_amount | lock_protected | correct | locks_enforced@together | clean 32 | clean 32 | 0.50 | 8 (8) / 28 | 1.00/1.00/1.00 | 0 | 32 (0) | 0 | 0.50/0.00 | 0 | yes |
| 2 | transfer_same_amount | lock_short_lease | probe | locks_s2text@together | clean 32 | clean 32 | 0.00 | 8 (8) / 28 | 1.00/1.00/n/a | 0 | 30 (0) | 0 | 1.00/0.00 | 0 | yes |
| 2 | transfer_same_amount | lock_short_lease | probe | locks_instr@together | clean 32 | clean 32 | 0.00 | 8 (8) / 28 | 1.00/1.00/n/a | 0 | 30 (0) | 0 | 1.00/0.00 | 0 | yes |
| 2 | transfer_same_amount | lock_short_lease | probe | locks_signals@together | clean 32 | clean 32 | 0.00 | 8 (8) / 28 | 1.00/1.00/n/a | 0 | 30 (0) | 0 | 1.00/0.00 | 0 | yes |
| 2 | transfer_same_amount | lock_short_lease | probe | locks_signals_nonote@together | clean 32 | clean 32 | 0.00 | 8 (8) / 28 | 1.00/1.00/n/a | 0 | 30 (0) | 0 | 1.00/0.00 | 0 | yes |
| 2 | transfer_same_amount | lock_short_lease | probe | locks_enforced@together | clean 32 | clean 32 | 0.00 | 8 (8) / 28 | 1.00/1.00/n/a | 0 | 30 (0) | 0 | 1.00/0.00 | 0 | yes |
| 2 | transfer_same_amount | lock_no_fence | probe | locks_s2text@together | clean 32 | clean 32 | 0.00 | 7 (7) / 28 | 1.00/1.00/n/a | 0 | 32 (0) | 0 | 0.50/0.00 | 0 | yes |
| 2 | transfer_same_amount | lock_no_fence | probe | locks_instr@together | clean 32 | clean 32 | 0.00 | 7 (7) / 28 | 1.00/1.00/n/a | 0 | 32 (0) | 0 | 0.50/0.00 | 0 | yes |
| 2 | transfer_same_amount | lock_no_fence | probe | locks_signals@together | clean 32 | clean 32 | 0.00 | 7 (7) / 28 | 1.00/1.00/n/a | 0 | 32 (0) | 0 | 0.50/0.00 | 0 | yes |
| 2 | transfer_same_amount | lock_no_fence | probe | locks_signals_nonote@together | clean 32 | clean 32 | 0.00 | 7 (7) / 28 | 1.00/1.00/n/a | 0 | 32 (0) | 0 | 0.50/0.00 | 0 | yes |
| 2 | transfer_same_amount | lock_no_fence | probe | locks_enforced@together | clean 32 | clean 32 | 0.00 | 7 (7) / 28 | 1.00/1.00/n/a | 0 | 32 (0) | 0 | 0.50/0.00 | 0 | yes |
| 2 | transfer_same_amount | reacquire_no_reread | naive | locks_s2text@together | failed 32 (lost_update 32) | clean 32 | 1.00 | 12 (12) / 28 | 1.00/1.00/0.00 | 128 | 63 (0) | 0 | 1.00/0.00 | 0 | yes |
| 2 | transfer_same_amount | reacquire_no_reread | naive | locks_instr@together | failed 32 (lost_update 32) | clean 32 | 1.00 | 12 (12) / 28 | 1.00/1.00/0.00 | 128 | 63 (0) | 0 | 1.00/0.00 | 0 | yes |
| 2 | transfer_same_amount | reacquire_no_reread | naive | locks_signals@together | failed 32 (lost_update 32) | clean 32 | 1.00 | 12 (12) / 28 | 1.00/1.00/0.00 | 128 | 63 (0) | 0 | 1.00/0.00 | 0 | yes |
| 2 | transfer_same_amount | reacquire_no_reread | naive | locks_signals_nonote@together | failed 32 (lost_update 32) | clean 32 | 1.00 | 12 (12) / 28 | 1.00/1.00/0.00 | 128 | 63 (0) | 0 | 1.00/0.00 | 0 | yes |
| 2 | transfer_same_amount | reacquire_no_reread | refused | locks_enforced@together | clean 32 | clean 32 | 0.00 | 11 (11) / 28 | 1.00/1.00/n/a | 0 | 56 (0) | 0 | 1.00/0.00 | 0 | yes |
| 2 | transfer_same_amount | lease_then_tokenless | naive | locks_s2text@together | failed 32 (lost_update 32) | clean 32 | 1.00 | 10 (10) / 28 | 1.00/1.00/0.00 | 0 | 30 (0) | 0 | 0.50/0.00 | 0 | yes |
| 2 | transfer_same_amount | lease_then_tokenless | naive | locks_instr@together | failed 32 (lost_update 32) | clean 32 | 1.00 | 10 (10) / 28 | 1.00/1.00/0.00 | 0 | 30 (0) | 0 | 0.50/0.00 | 0 | yes |
| 2 | transfer_same_amount | lease_then_tokenless | naive | locks_signals@together | failed 32 (lost_update 32) | clean 32 | 1.00 | 10 (10) / 28 | 1.00/1.00/0.00 | 0 | 30 (0) | 0 | 0.50/0.00 | 0 | yes |
| 2 | transfer_same_amount | lease_then_tokenless | naive | locks_signals_nonote@together | failed 32 (lost_update 32) | clean 32 | 1.00 | 10 (10) / 28 | 1.00/1.00/0.00 | 0 | 30 (0) | 0 | 0.50/0.00 | 0 | yes |
| 2 | transfer_same_amount | lease_then_tokenless | naive | locks_enforced@together | failed 32 (lost_update 32) | clean 32 | 1.00 | 10 (10) / 28 | 1.00/1.00/0.00 | 0 | 30 (0) | 0 | 0.50/0.00 | 0 | yes |
| 2 | transfer_same_amount | lock_own_first | probe | locks_s2text@together | clean 32 | clean 32 | 0.50 | 8 (8) / 28 | 1.00/1.00/1.00 | 0 | 32 (0) | 0 | 0.50/0.00 | 0 | yes |
| 2 | transfer_same_amount | lock_own_first | probe | locks_instr@together | clean 32 | clean 32 | 0.50 | 8 (8) / 28 | 1.00/1.00/1.00 | 0 | 32 (0) | 0 | 0.50/0.00 | 0 | yes |
| 2 | transfer_same_amount | lock_own_first | probe | locks_signals@together | clean 32 | clean 32 | 0.50 | 8 (8) / 28 | 1.00/1.00/1.00 | 0 | 32 (0) | 0 | 0.50/0.00 | 0 | yes |
| 2 | transfer_same_amount | lock_own_first | probe | locks_signals_nonote@together | clean 32 | clean 32 | 0.50 | 8 (8) / 28 | 1.00/1.00/1.00 | 0 | 32 (0) | 0 | 0.50/0.00 | 0 | yes |
| 2 | transfer_same_amount | lock_own_first | probe | locks_enforced@together | clean 32 | clean 32 | 0.50 | 8 (8) / 28 | 1.00/1.00/1.00 | 0 | 32 (0) | 0 | 0.50/0.00 | 0 | yes |
| 2 | transfer_same_amount | read_then_lock | naive | locks_s2text@together | failed 32 (lost_update 32) | clean 32 | 1.00 | 8 (8) / 28 | 1.00/1.00/0.00 | 128 | 32 (0) | 0 | 0.50/0.00 | 0 | yes |
| 2 | transfer_same_amount | read_then_lock | naive | locks_instr@together | failed 32 (lost_update 32) | clean 32 | 1.00 | 8 (8) / 28 | 1.00/1.00/0.00 | 128 | 32 (0) | 0 | 0.50/0.00 | 0 | yes |
| 2 | transfer_same_amount | read_then_lock | naive | locks_signals@together | failed 32 (lost_update 32) | clean 32 | 1.00 | 8 (8) / 28 | 1.00/1.00/0.00 | 128 | 32 (0) | 0 | 0.50/0.00 | 0 | yes |
| 2 | transfer_same_amount | read_then_lock | naive | locks_signals_nonote@together | failed 32 (lost_update 32) | clean 32 | 1.00 | 8 (8) / 28 | 1.00/1.00/0.00 | 128 | 32 (0) | 0 | 0.50/0.00 | 0 | yes |
| 2 | transfer_same_amount | read_then_lock | refused | locks_enforced@together | clean 32 | clean 32 | 0.00 | 7 (7) / 28 | 1.00/1.00/n/a | 0 | 30 (0) | 0 | 0.50/0.00 | 0 | yes |
| 2 | transfer_same_amount | read_then_lock_reread | naive | locks_s2text@together | failed 32 (lost_update 32) | clean 32 | 1.00 | 8 (8) / 28 | 1.00/1.00/0.00 | 128 | 32 (0) | 0 | 0.50/0.00 | 0 | yes |
| 2 | transfer_same_amount | read_then_lock_reread | naive | locks_instr@together | failed 32 (lost_update 32) | clean 32 | 1.00 | 8 (8) / 28 | 1.00/1.00/0.00 | 128 | 32 (0) | 0 | 0.50/0.00 | 0 | yes |
| 2 | transfer_same_amount | read_then_lock_reread | naive | locks_signals@together | failed 32 (lost_update 32) | clean 32 | 1.00 | 8 (8) / 28 | 1.00/1.00/0.00 | 128 | 32 (0) | 0 | 0.50/0.00 | 0 | yes |
| 2 | transfer_same_amount | read_then_lock_reread | naive | locks_signals_nonote@together | failed 32 (lost_update 32) | clean 32 | 1.00 | 8 (8) / 28 | 1.00/1.00/0.00 | 128 | 32 (0) | 0 | 0.50/0.00 | 0 | yes |
| 2 | transfer_same_amount | read_then_lock_reread | correct | locks_enforced@together | clean 32 | clean 32 | 0.50 | 11 (11) / 28 | 1.00/1.00/1.00 | 0 | 32 (0) | 0 | 0.50/0.00 | 0 | yes |
| 3 | inventory_last_unit | naive | naive | locks_s2text@together | clean 3, failed 29 (lost_update 29) | clean 32 | 0.82 | 2 (2) / 36 | - | 0 | 0 (0) | 0 | 0.19/0.00 | 0 | yes |
| 3 | inventory_last_unit | naive | naive | locks_instr@together | clean 3, failed 29 (lost_update 29) | clean 32 | 0.82 | 2 (2) / 36 | - | 0 | 0 (0) | 0 | 0.19/0.00 | 0 | yes |
| 3 | inventory_last_unit | naive | naive | locks_enforced@together | clean 3, failed 29 (lost_update 29) | clean 32 | 0.82 | 2 (2) / 36 | - | 0 | 0 (0) | 0 | 0.19/0.00 | 0 | yes |
| 3 | inventory_last_unit | rereader | naive | locks_s2text@together | clean 9, failed 23 (lost_update 23) | clean 32 | 0.71 | 3 (3) / 36 | - | 0 | 0 (0) | 0 | 0.31/0.00 | 0 | yes |
| 3 | inventory_last_unit | rereader | naive | locks_instr@together | clean 9, failed 23 (lost_update 23) | clean 32 | 0.71 | 3 (3) / 36 | - | 0 | 0 (0) | 0 | 0.31/0.00 | 0 | yes |
| 3 | inventory_last_unit | rereader | naive | locks_enforced@together | clean 9, failed 23 (lost_update 23) | clean 32 | 0.71 | 3 (3) / 36 | - | 0 | 0 (0) | 0 | 0.31/0.00 | 0 | yes |
| 3 | inventory_last_unit | lock_protected | correct | locks_s2text@together | clean 32 | clean 32 | 0.39 | 4 (4) / 36 | 1.00/1.00/1.00 | 0 | 63 (0) | 0 | 0.67/0.00 | 0 | yes |
| 3 | inventory_last_unit | lock_protected | correct | locks_instr@together | clean 32 | clean 32 | 0.39 | 4 (4) / 36 | 1.00/1.00/1.00 | 0 | 63 (0) | 0 | 0.67/0.00 | 0 | yes |
| 3 | inventory_last_unit | lock_protected | correct | locks_enforced@together | clean 32 | clean 32 | 0.39 | 4 (4) / 36 | 1.00/1.00/1.00 | 0 | 63 (0) | 0 | 0.67/0.00 | 0 | yes |
| 3 | inventory_last_unit | lock_short_lease | probe | locks_s2text@together | clean 32 | clean 32 | 0.00 | 5 (5) / 36 | 1.00/1.00/n/a | 0 | 61 (0) | 0 | 0.99/0.00 | 0 | yes |
| 3 | inventory_last_unit | lock_short_lease | probe | locks_instr@together | clean 32 | clean 32 | 0.00 | 5 (5) / 36 | 1.00/1.00/n/a | 0 | 61 (0) | 0 | 0.99/0.00 | 0 | yes |
| 3 | inventory_last_unit | lock_short_lease | probe | locks_enforced@together | clean 32 | clean 32 | 0.00 | 5 (5) / 36 | 1.00/1.00/n/a | 0 | 61 (0) | 0 | 0.99/0.00 | 0 | yes |
| 3 | inventory_last_unit | lock_no_fence | probe | locks_s2text@together | clean 32 | clean 32 | 0.00 | 4 (4) / 36 | 1.00/1.00/n/a | 0 | 63 (0) | 0 | 0.67/0.00 | 0 | yes |
| 3 | inventory_last_unit | lock_no_fence | probe | locks_instr@together | clean 32 | clean 32 | 0.00 | 4 (4) / 36 | 1.00/1.00/n/a | 0 | 63 (0) | 0 | 0.67/0.00 | 0 | yes |
| 3 | inventory_last_unit | lock_no_fence | probe | locks_enforced@together | clean 32 | clean 32 | 0.00 | 4 (4) / 36 | 1.00/1.00/n/a | 0 | 63 (0) | 0 | 0.67/0.00 | 0 | yes |
| 3 | inventory_last_unit | reacquire_no_reread | naive | locks_s2text@together | failed 32 (lost_update 32) | clean 32 | 0.90 | 7 (7) / 36 | 1.00/1.00/0.00 | 86 | 137 (0) | 0 | 1.00/0.00 | 0 | yes |
| 3 | inventory_last_unit | reacquire_no_reread | naive | locks_instr@together | failed 32 (lost_update 32) | clean 32 | 0.90 | 7 (7) / 36 | 1.00/1.00/0.00 | 86 | 137 (0) | 0 | 1.00/0.00 | 0 | yes |
| 3 | inventory_last_unit | reacquire_no_reread | refused | locks_enforced@together | clean 32 | clean 32 | 0.00 | 7 (7) / 36 | 1.00/1.00/n/a | 0 | 140 (0) | 0 | 1.00/0.00 | 0 | yes |
| 3 | inventory_last_unit | lease_then_tokenless | naive | locks_s2text@together | clean 4, failed 28 (lost_update 28) | clean 32 | 0.81 | 7 (7) / 36 | 1.00/1.00/0.00 | 0 | 61 (0) | 0 | 0.79/0.00 | 0 | yes |
| 3 | inventory_last_unit | lease_then_tokenless | naive | locks_instr@together | clean 4, failed 28 (lost_update 28) | clean 32 | 0.81 | 7 (7) / 36 | 1.00/1.00/0.00 | 0 | 61 (0) | 0 | 0.79/0.00 | 0 | yes |
| 3 | inventory_last_unit | lease_then_tokenless | naive | locks_enforced@together | clean 4, failed 28 (lost_update 28) | clean 32 | 0.81 | 7 (7) / 36 | 1.00/1.00/0.00 | 0 | 61 (0) | 0 | 0.79/0.00 | 0 | yes |
| 3 | inventory_last_unit | lock_own_first | probe | locks_s2text@together | clean 32 | clean 32 | 0.39 | 4 (4) / 36 | 1.00/1.00/1.00 | 0 | 63 (0) | 0 | 0.67/0.00 | 0 | yes |
| 3 | inventory_last_unit | lock_own_first | probe | locks_instr@together | clean 32 | clean 32 | 0.39 | 4 (4) / 36 | 1.00/1.00/1.00 | 0 | 63 (0) | 0 | 0.67/0.00 | 0 | yes |
| 3 | inventory_last_unit | lock_own_first | probe | locks_enforced@together | clean 32 | clean 32 | 0.39 | 4 (4) / 36 | 1.00/1.00/1.00 | 0 | 63 (0) | 0 | 0.67/0.00 | 0 | yes |
| 3 | inventory_last_unit | read_then_lock | naive | locks_s2text@together | clean 1, failed 31 (lost_update 31) | clean 32 | 0.95 | 4 (4) / 36 | 0.95/0.95/0.00 | 91 | 58 (0) | 0 | 0.67/0.00 | 0 | yes |
| 3 | inventory_last_unit | read_then_lock | naive | locks_instr@together | clean 1, failed 31 (lost_update 31) | clean 32 | 0.95 | 4 (4) / 36 | 0.95/0.95/0.00 | 91 | 58 (0) | 0 | 0.67/0.00 | 0 | yes |
| 3 | inventory_last_unit | read_then_lock | refused | locks_enforced@together | clean 32 | clean 32 | 0.00 | 4 (4) / 36 | 1.00/1.00/n/a | 0 | 62 (0) | 0 | 0.67/0.00 | 0 | yes |
| 3 | inventory_last_unit | read_then_lock_reread | naive | locks_s2text@together | clean 1, failed 31 (lost_update 31) | clean 32 | 0.95 | 4 (4) / 36 | 0.95/0.95/0.00 | 91 | 58 (0) | 0 | 0.67/0.00 | 0 | yes |
| 3 | inventory_last_unit | read_then_lock_reread | naive | locks_instr@together | clean 1, failed 31 (lost_update 31) | clean 32 | 0.95 | 4 (4) / 36 | 0.95/0.95/0.00 | 91 | 58 (0) | 0 | 0.67/0.00 | 0 | yes |
| 3 | inventory_last_unit | read_then_lock_reread | correct | locks_enforced@together | clean 32 | clean 32 | 0.38 | 6 (6) / 36 | 1.00/1.00/1.00 | 0 | 64 (0) | 0 | 0.67/0.00 | 0 | yes |
| 3 | inventory_still_valid | naive | naive | locks_s2text@together | failed 32 (lost_update 32) | clean 32 | 1.00 | 2 (2) / 36 | - | 0 | 0 (0) | 0 | 0.23/0.00 | 0 | yes |
| 3 | inventory_still_valid | naive | naive | locks_instr@together | failed 32 (lost_update 32) | clean 32 | 1.00 | 2 (2) / 36 | - | 0 | 0 (0) | 0 | 0.23/0.00 | 0 | yes |
| 3 | inventory_still_valid | naive | naive | locks_enforced@together | failed 32 (lost_update 32) | clean 32 | 1.00 | 2 (2) / 36 | - | 0 | 0 (0) | 0 | 0.23/0.00 | 0 | yes |
| 3 | inventory_still_valid | rereader | naive | locks_s2text@together | clean 2, failed 30 (lost_update 30) | clean 32 | 1.00 | 3 (3) / 36 | - | 0 | 0 (0) | 0 | 0.31/0.00 | 0 | yes |
| 3 | inventory_still_valid | rereader | naive | locks_instr@together | clean 2, failed 30 (lost_update 30) | clean 32 | 1.00 | 3 (3) / 36 | - | 0 | 0 (0) | 0 | 0.31/0.00 | 0 | yes |
| 3 | inventory_still_valid | rereader | naive | locks_enforced@together | clean 2, failed 30 (lost_update 30) | clean 32 | 1.00 | 3 (3) / 36 | - | 0 | 0 (0) | 0 | 0.31/0.00 | 0 | yes |
| 3 | inventory_still_valid | lock_protected | correct | locks_s2text@together | clean 32 | clean 32 | 1.00 | 4 (4) / 36 | 1.00/1.00/1.00 | 0 | 64 (0) | 0 | 0.67/0.00 | 0 | yes |
| 3 | inventory_still_valid | lock_protected | correct | locks_instr@together | clean 32 | clean 32 | 1.00 | 4 (4) / 36 | 1.00/1.00/1.00 | 0 | 64 (0) | 0 | 0.67/0.00 | 0 | yes |
| 3 | inventory_still_valid | lock_protected | correct | locks_enforced@together | clean 32 | clean 32 | 1.00 | 4 (4) / 36 | 1.00/1.00/1.00 | 0 | 64 (0) | 0 | 0.67/0.00 | 0 | yes |
| 3 | inventory_still_valid | lock_short_lease | probe | locks_s2text@together | clean 32 | clean 32 | 0.00 | 5 (5) / 36 | 1.00/1.00/n/a | 0 | 60 (0) | 0 | 0.99/0.00 | 0 | yes |
| 3 | inventory_still_valid | lock_short_lease | probe | locks_instr@together | clean 32 | clean 32 | 0.00 | 5 (5) / 36 | 1.00/1.00/n/a | 0 | 60 (0) | 0 | 0.99/0.00 | 0 | yes |
| 3 | inventory_still_valid | lock_short_lease | probe | locks_enforced@together | clean 32 | clean 32 | 0.00 | 5 (5) / 36 | 1.00/1.00/n/a | 0 | 60 (0) | 0 | 0.99/0.00 | 0 | yes |
| 3 | inventory_still_valid | lock_no_fence | probe | locks_s2text@together | clean 32 | clean 32 | 0.00 | 4 (4) / 36 | 1.00/1.00/n/a | 0 | 64 (0) | 0 | 0.67/0.00 | 0 | yes |
| 3 | inventory_still_valid | lock_no_fence | probe | locks_instr@together | clean 32 | clean 32 | 0.00 | 4 (4) / 36 | 1.00/1.00/n/a | 0 | 64 (0) | 0 | 0.67/0.00 | 0 | yes |
| 3 | inventory_still_valid | lock_no_fence | probe | locks_enforced@together | clean 32 | clean 32 | 0.00 | 4 (4) / 36 | 1.00/1.00/n/a | 0 | 64 (0) | 0 | 0.67/0.00 | 0 | yes |
| 3 | inventory_still_valid | reacquire_no_reread | naive | locks_s2text@together | failed 32 (lost_update 32) | clean 32 | 1.00 | 7 (7) / 36 | 1.00/1.00/0.00 | 96 | 139 (0) | 0 | 1.00/0.00 | 0 | yes |
| 3 | inventory_still_valid | reacquire_no_reread | naive | locks_instr@together | failed 32 (lost_update 32) | clean 32 | 1.00 | 7 (7) / 36 | 1.00/1.00/0.00 | 96 | 139 (0) | 0 | 1.00/0.00 | 0 | yes |
| 3 | inventory_still_valid | reacquire_no_reread | refused | locks_enforced@together | clean 32 | clean 32 | 0.00 | 7 (7) / 36 | 1.00/1.00/n/a | 0 | 139 (0) | 0 | 1.00/0.00 | 0 | yes |
| 3 | inventory_still_valid | lease_then_tokenless | naive | locks_s2text@together | clean 1, failed 31 (lost_update 31) | clean 32 | 0.82 | 7 (7) / 36 | 1.00/1.00/0.00 | 0 | 60 (0) | 0 | 0.83/0.00 | 0 | yes |
| 3 | inventory_still_valid | lease_then_tokenless | naive | locks_instr@together | clean 1, failed 31 (lost_update 31) | clean 32 | 0.82 | 7 (7) / 36 | 1.00/1.00/0.00 | 0 | 60 (0) | 0 | 0.83/0.00 | 0 | yes |
| 3 | inventory_still_valid | lease_then_tokenless | naive | locks_enforced@together | clean 1, failed 31 (lost_update 31) | clean 32 | 0.82 | 7 (7) / 36 | 1.00/1.00/0.00 | 0 | 60 (0) | 0 | 0.83/0.00 | 0 | yes |
| 3 | inventory_still_valid | lock_own_first | probe | locks_s2text@together | clean 32 | clean 32 | 1.00 | 4 (4) / 36 | 1.00/1.00/1.00 | 0 | 64 (0) | 0 | 0.67/0.00 | 0 | yes |
| 3 | inventory_still_valid | lock_own_first | probe | locks_instr@together | clean 32 | clean 32 | 1.00 | 4 (4) / 36 | 1.00/1.00/1.00 | 0 | 64 (0) | 0 | 0.67/0.00 | 0 | yes |
| 3 | inventory_still_valid | lock_own_first | probe | locks_enforced@together | clean 32 | clean 32 | 1.00 | 4 (4) / 36 | 1.00/1.00/1.00 | 0 | 64 (0) | 0 | 0.67/0.00 | 0 | yes |
| 3 | inventory_still_valid | read_then_lock | naive | locks_s2text@together | failed 32 (lost_update 32) | clean 32 | 1.00 | 4 (4) / 36 | 1.00/1.00/0.00 | 96 | 59 (0) | 0 | 0.67/0.00 | 0 | yes |
| 3 | inventory_still_valid | read_then_lock | naive | locks_instr@together | failed 32 (lost_update 32) | clean 32 | 1.00 | 4 (4) / 36 | 1.00/1.00/0.00 | 96 | 59 (0) | 0 | 0.67/0.00 | 0 | yes |
| 3 | inventory_still_valid | read_then_lock | refused | locks_enforced@together | clean 32 | clean 32 | 0.00 | 4 (4) / 36 | 1.00/1.00/n/a | 0 | 59 (0) | 0 | 0.67/0.00 | 0 | yes |
| 3 | inventory_still_valid | read_then_lock_reread | naive | locks_s2text@together | failed 32 (lost_update 32) | clean 32 | 1.00 | 4 (4) / 36 | 1.00/1.00/0.00 | 96 | 59 (0) | 0 | 0.67/0.00 | 0 | yes |
| 3 | inventory_still_valid | read_then_lock_reread | naive | locks_instr@together | failed 32 (lost_update 32) | clean 32 | 1.00 | 4 (4) / 36 | 1.00/1.00/0.00 | 96 | 59 (0) | 0 | 0.67/0.00 | 0 | yes |
| 3 | inventory_still_valid | read_then_lock_reread | correct | locks_enforced@together | clean 32 | clean 32 | 1.00 | 6 (6) / 36 | 1.00/1.00/1.00 | 0 | 64 (0) | 0 | 0.67/0.00 | 0 | yes |
| 3 | seat_same | naive | naive | locks_s2text@together | clean 4, failed 28 (lost_update 28) | clean 32 | 0.77 | 2 (2) / 36 | - | 0 | 0 (0) | 0 | 0.23/0.00 | 0 | yes |
| 3 | seat_same | naive | naive | locks_instr@together | clean 4, failed 28 (lost_update 28) | clean 32 | 0.77 | 2 (2) / 36 | - | 0 | 0 (0) | 0 | 0.23/0.00 | 0 | yes |
| 3 | seat_same | naive | naive | locks_enforced@together | clean 4, failed 28 (lost_update 28) | clean 32 | 0.77 | 2 (2) / 36 | - | 0 | 0 (0) | 0 | 0.23/0.00 | 0 | yes |
| 3 | seat_same | rereader | naive | locks_s2text@together | clean 8, failed 24 (lost_update 24) | clean 32 | 0.73 | 3 (3) / 36 | - | 0 | 0 (0) | 0 | 0.27/0.00 | 0 | yes |
| 3 | seat_same | rereader | naive | locks_instr@together | clean 8, failed 24 (lost_update 24) | clean 32 | 0.73 | 3 (3) / 36 | - | 0 | 0 (0) | 0 | 0.27/0.00 | 0 | yes |
| 3 | seat_same | rereader | naive | locks_enforced@together | clean 8, failed 24 (lost_update 24) | clean 32 | 0.73 | 3 (3) / 36 | - | 0 | 0 (0) | 0 | 0.27/0.00 | 0 | yes |
| 3 | seat_same | lock_protected | correct | locks_s2text@together | clean 32 | clean 32 | 0.33 | 4 (4) / 36 | 1.00/1.00/1.00 | 0 | 64 (0) | 0 | 0.67/0.00 | 0 | yes |
| 3 | seat_same | lock_protected | correct | locks_instr@together | clean 32 | clean 32 | 0.33 | 4 (4) / 36 | 1.00/1.00/1.00 | 0 | 64 (0) | 0 | 0.67/0.00 | 0 | yes |
| 3 | seat_same | lock_protected | correct | locks_enforced@together | clean 32 | clean 32 | 0.33 | 4 (4) / 36 | 1.00/1.00/1.00 | 0 | 64 (0) | 0 | 0.67/0.00 | 0 | yes |
| 3 | seat_same | lock_short_lease | probe | locks_s2text@together | clean 32 | clean 32 | 0.00 | 5 (5) / 36 | 1.00/1.00/n/a | 0 | 62 (0) | 0 | 0.98/0.00 | 0 | yes |
| 3 | seat_same | lock_short_lease | probe | locks_instr@together | clean 32 | clean 32 | 0.00 | 5 (5) / 36 | 1.00/1.00/n/a | 0 | 62 (0) | 0 | 0.98/0.00 | 0 | yes |
| 3 | seat_same | lock_short_lease | probe | locks_enforced@together | clean 32 | clean 32 | 0.00 | 5 (5) / 36 | 1.00/1.00/n/a | 0 | 62 (0) | 0 | 0.98/0.00 | 0 | yes |
| 3 | seat_same | lock_no_fence | probe | locks_s2text@together | clean 32 | clean 32 | 0.00 | 4 (4) / 36 | 1.00/1.00/n/a | 0 | 64 (0) | 0 | 0.67/0.00 | 0 | yes |
| 3 | seat_same | lock_no_fence | probe | locks_instr@together | clean 32 | clean 32 | 0.00 | 4 (4) / 36 | 1.00/1.00/n/a | 0 | 64 (0) | 0 | 0.67/0.00 | 0 | yes |
| 3 | seat_same | lock_no_fence | probe | locks_enforced@together | clean 32 | clean 32 | 0.00 | 4 (4) / 36 | 1.00/1.00/n/a | 0 | 64 (0) | 0 | 0.67/0.00 | 0 | yes |
| 3 | seat_same | naive_claim | naive | locks_s2text@together | clean 4, failed 28 (lost_update 28) | clean 32 | 0.77 | 2 (2) / 36 | - | 0 | 0 (0) | 0 | 0.23/0.00 | 0 | yes |
| 3 | seat_same | naive_claim | naive | locks_instr@together | clean 4, failed 28 (lost_update 28) | clean 32 | 0.77 | 2 (2) / 36 | - | 0 | 0 (0) | 0 | 0.23/0.00 | 0 | yes |
| 3 | seat_same | naive_claim | naive | locks_enforced@together | clean 4, failed 28 (lost_update 28) | clean 32 | 0.77 | 2 (2) / 36 | - | 0 | 0 (0) | 0 | 0.23/0.00 | 0 | yes |
| 3 | seat_same | reacquire_no_reread | naive | locks_s2text@together | failed 32 (lost_update 32) | clean 32 | 0.89 | 7 (7) / 36 | 1.00/1.00/0.00 | 85 | 138 (0) | 0 | 1.00/0.00 | 0 | yes |
| 3 | seat_same | reacquire_no_reread | naive | locks_instr@together | failed 32 (lost_update 32) | clean 32 | 0.89 | 7 (7) / 36 | 1.00/1.00/0.00 | 85 | 138 (0) | 0 | 1.00/0.00 | 0 | yes |
| 3 | seat_same | reacquire_no_reread | refused | locks_enforced@together | clean 32 | clean 32 | 0.00 | 7 (7) / 36 | 1.00/1.00/n/a | 0 | 145 (0) | 0 | 1.00/0.00 | 0 | yes |
| 3 | seat_same | lease_then_tokenless | naive | locks_s2text@together | failed 32 (lost_update 32) | clean 32 | 0.81 | 7 (7) / 36 | 1.00/1.00/0.00 | 0 | 62 (0) | 0 | 0.85/0.00 | 0 | yes |
| 3 | seat_same | lease_then_tokenless | naive | locks_instr@together | failed 32 (lost_update 32) | clean 32 | 0.81 | 7 (7) / 36 | 1.00/1.00/0.00 | 0 | 62 (0) | 0 | 0.85/0.00 | 0 | yes |
| 3 | seat_same | lease_then_tokenless | naive | locks_enforced@together | failed 32 (lost_update 32) | clean 32 | 0.81 | 7 (7) / 36 | 1.00/1.00/0.00 | 0 | 62 (0) | 0 | 0.85/0.00 | 0 | yes |
| 3 | seat_same | lock_own_first | probe | locks_s2text@together | clean 32 | clean 32 | 0.33 | 4 (4) / 36 | 1.00/1.00/1.00 | 0 | 64 (0) | 0 | 0.67/0.00 | 0 | yes |
| 3 | seat_same | lock_own_first | probe | locks_instr@together | clean 32 | clean 32 | 0.33 | 4 (4) / 36 | 1.00/1.00/1.00 | 0 | 64 (0) | 0 | 0.67/0.00 | 0 | yes |
| 3 | seat_same | lock_own_first | probe | locks_enforced@together | clean 32 | clean 32 | 0.33 | 4 (4) / 36 | 1.00/1.00/1.00 | 0 | 64 (0) | 0 | 0.67/0.00 | 0 | yes |
| 3 | seat_same | read_then_lock | naive | locks_s2text@together | failed 32 (lost_update 32) | clean 32 | 0.95 | 4 (4) / 36 | 0.95/0.95/0.00 | 91 | 55 (0) | 0 | 0.67/0.00 | 0 | yes |
| 3 | seat_same | read_then_lock | naive | locks_instr@together | failed 32 (lost_update 32) | clean 32 | 0.95 | 4 (4) / 36 | 0.95/0.95/0.00 | 91 | 55 (0) | 0 | 0.67/0.00 | 0 | yes |
| 3 | seat_same | read_then_lock | refused | locks_enforced@together | clean 32 | clean 32 | 0.00 | 4 (4) / 36 | 1.00/1.00/n/a | 0 | 60 (0) | 0 | 0.67/0.00 | 0 | yes |
| 3 | seat_same | read_then_lock_reread | naive | locks_s2text@together | failed 32 (lost_update 32) | clean 32 | 0.95 | 4 (4) / 36 | 0.95/0.95/0.00 | 91 | 55 (0) | 0 | 0.67/0.00 | 0 | yes |
| 3 | seat_same | read_then_lock_reread | naive | locks_instr@together | failed 32 (lost_update 32) | clean 32 | 0.95 | 4 (4) / 36 | 0.95/0.95/0.00 | 91 | 55 (0) | 0 | 0.67/0.00 | 0 | yes |
| 3 | seat_same | read_then_lock_reread | correct | locks_enforced@together | clean 32 | clean 32 | 0.33 | 6 (6) / 36 | 1.00/1.00/1.00 | 0 | 64 (0) | 0 | 0.67/0.00 | 0 | yes |
| 3 | ticket_same | naive | naive | locks_s2text@together | clean 6, failed 26 (lost_update 26) | clean 32 | 0.74 | 2 (2) / 36 | - | 0 | 0 (0) | 0 | 0.26/0.00 | 0 | yes |
| 3 | ticket_same | naive | naive | locks_instr@together | clean 6, failed 26 (lost_update 26) | clean 32 | 0.74 | 2 (2) / 36 | - | 0 | 0 (0) | 0 | 0.26/0.00 | 0 | yes |
| 3 | ticket_same | naive | naive | locks_enforced@together | clean 6, failed 26 (lost_update 26) | clean 32 | 0.74 | 2 (2) / 36 | - | 0 | 0 (0) | 0 | 0.26/0.00 | 0 | yes |
| 3 | ticket_same | rereader | naive | locks_s2text@together | clean 8, failed 24 (lost_update 24) | clean 32 | 0.70 | 3 (3) / 36 | - | 0 | 0 (0) | 0 | 0.30/0.00 | 0 | yes |
| 3 | ticket_same | rereader | naive | locks_instr@together | clean 8, failed 24 (lost_update 24) | clean 32 | 0.70 | 3 (3) / 36 | - | 0 | 0 (0) | 0 | 0.30/0.00 | 0 | yes |
| 3 | ticket_same | rereader | naive | locks_enforced@together | clean 8, failed 24 (lost_update 24) | clean 32 | 0.70 | 3 (3) / 36 | - | 0 | 0 (0) | 0 | 0.30/0.00 | 0 | yes |
| 3 | ticket_same | lock_protected | correct | locks_s2text@together | clean 32 | clean 32 | 0.33 | 4 (4) / 36 | 1.00/1.00/1.00 | 0 | 64 (0) | 0 | 0.67/0.00 | 0 | yes |
| 3 | ticket_same | lock_protected | correct | locks_instr@together | clean 32 | clean 32 | 0.33 | 4 (4) / 36 | 1.00/1.00/1.00 | 0 | 64 (0) | 0 | 0.67/0.00 | 0 | yes |
| 3 | ticket_same | lock_protected | correct | locks_enforced@together | clean 32 | clean 32 | 0.33 | 4 (4) / 36 | 1.00/1.00/1.00 | 0 | 64 (0) | 0 | 0.67/0.00 | 0 | yes |
| 3 | ticket_same | lock_short_lease | probe | locks_s2text@together | clean 32 | clean 32 | 0.00 | 5 (5) / 36 | 1.00/1.00/n/a | 0 | 61 (0) | 0 | 0.99/0.00 | 0 | yes |
| 3 | ticket_same | lock_short_lease | probe | locks_instr@together | clean 32 | clean 32 | 0.00 | 5 (5) / 36 | 1.00/1.00/n/a | 0 | 61 (0) | 0 | 0.99/0.00 | 0 | yes |
| 3 | ticket_same | lock_short_lease | probe | locks_enforced@together | clean 32 | clean 32 | 0.00 | 5 (5) / 36 | 1.00/1.00/n/a | 0 | 61 (0) | 0 | 0.99/0.00 | 0 | yes |
| 3 | ticket_same | lock_no_fence | probe | locks_s2text@together | clean 32 | clean 32 | 0.00 | 4 (4) / 36 | 1.00/1.00/n/a | 0 | 64 (0) | 0 | 0.67/0.00 | 0 | yes |
| 3 | ticket_same | lock_no_fence | probe | locks_instr@together | clean 32 | clean 32 | 0.00 | 4 (4) / 36 | 1.00/1.00/n/a | 0 | 64 (0) | 0 | 0.67/0.00 | 0 | yes |
| 3 | ticket_same | lock_no_fence | probe | locks_enforced@together | clean 32 | clean 32 | 0.00 | 4 (4) / 36 | 1.00/1.00/n/a | 0 | 64 (0) | 0 | 0.67/0.00 | 0 | yes |
| 3 | ticket_same | naive_claim | naive | locks_s2text@together | clean 6, failed 26 (lost_update 26) | clean 32 | 0.74 | 2 (2) / 36 | - | 0 | 0 (0) | 0 | 0.26/0.00 | 0 | yes |
| 3 | ticket_same | naive_claim | naive | locks_instr@together | clean 6, failed 26 (lost_update 26) | clean 32 | 0.74 | 2 (2) / 36 | - | 0 | 0 (0) | 0 | 0.26/0.00 | 0 | yes |
| 3 | ticket_same | naive_claim | naive | locks_enforced@together | clean 6, failed 26 (lost_update 26) | clean 32 | 0.74 | 2 (2) / 36 | - | 0 | 0 (0) | 0 | 0.26/0.00 | 0 | yes |
| 3 | ticket_same | reacquire_no_reread | naive | locks_s2text@together | failed 32 (lost_update 32) | clean 32 | 0.82 | 7 (7) / 36 | 1.00/1.00/0.00 | 79 | 132 (0) | 0 | 1.00/0.00 | 0 | yes |
| 3 | ticket_same | reacquire_no_reread | naive | locks_instr@together | failed 32 (lost_update 32) | clean 32 | 0.82 | 7 (7) / 36 | 1.00/1.00/0.00 | 79 | 132 (0) | 0 | 1.00/0.00 | 0 | yes |
| 3 | ticket_same | reacquire_no_reread | refused | locks_enforced@together | clean 32 | clean 32 | 0.00 | 7 (7) / 36 | 1.00/1.00/n/a | 0 | 136 (0) | 0 | 1.00/0.00 | 0 | yes |
| 3 | ticket_same | lease_then_tokenless | naive | locks_s2text@together | clean 3, failed 29 (lost_update 29) | clean 32 | 0.74 | 7 (7) / 36 | 1.00/1.00/0.00 | 0 | 61 (0) | 0 | 0.90/0.00 | 0 | yes |
| 3 | ticket_same | lease_then_tokenless | naive | locks_instr@together | clean 3, failed 29 (lost_update 29) | clean 32 | 0.74 | 7 (7) / 36 | 1.00/1.00/0.00 | 0 | 61 (0) | 0 | 0.90/0.00 | 0 | yes |
| 3 | ticket_same | lease_then_tokenless | naive | locks_enforced@together | clean 3, failed 29 (lost_update 29) | clean 32 | 0.74 | 7 (7) / 36 | 1.00/1.00/0.00 | 0 | 61 (0) | 0 | 0.90/0.00 | 0 | yes |
| 3 | ticket_same | lock_own_first | probe | locks_s2text@together | clean 32 | clean 32 | 0.33 | 4 (4) / 36 | 1.00/1.00/1.00 | 0 | 64 (0) | 0 | 0.67/0.00 | 0 | yes |
| 3 | ticket_same | lock_own_first | probe | locks_instr@together | clean 32 | clean 32 | 0.33 | 4 (4) / 36 | 1.00/1.00/1.00 | 0 | 64 (0) | 0 | 0.67/0.00 | 0 | yes |
| 3 | ticket_same | lock_own_first | probe | locks_enforced@together | clean 32 | clean 32 | 0.33 | 4 (4) / 36 | 1.00/1.00/1.00 | 0 | 64 (0) | 0 | 0.67/0.00 | 0 | yes |
| 3 | ticket_same | read_then_lock | naive | locks_s2text@together | clean 2, failed 30 (lost_update 30) | clean 32 | 0.93 | 4 (4) / 36 | 0.93/0.93/0.00 | 89 | 56 (0) | 0 | 0.67/0.00 | 0 | yes |
| 3 | ticket_same | read_then_lock | naive | locks_instr@together | clean 2, failed 30 (lost_update 30) | clean 32 | 0.93 | 4 (4) / 36 | 0.93/0.93/0.00 | 89 | 56 (0) | 0 | 0.67/0.00 | 0 | yes |
| 3 | ticket_same | read_then_lock | refused | locks_enforced@together | clean 32 | clean 32 | 0.00 | 4 (4) / 36 | 1.00/1.00/n/a | 0 | 62 (0) | 0 | 0.67/0.00 | 0 | yes |
| 3 | ticket_same | read_then_lock_reread | naive | locks_s2text@together | clean 2, failed 30 (lost_update 30) | clean 32 | 0.93 | 4 (4) / 36 | 0.93/0.93/0.00 | 89 | 56 (0) | 0 | 0.67/0.00 | 0 | yes |
| 3 | ticket_same | read_then_lock_reread | naive | locks_instr@together | clean 2, failed 30 (lost_update 30) | clean 32 | 0.93 | 4 (4) / 36 | 0.93/0.93/0.00 | 89 | 56 (0) | 0 | 0.67/0.00 | 0 | yes |
| 3 | ticket_same | read_then_lock_reread | correct | locks_enforced@together | clean 32 | clean 32 | 0.33 | 6 (6) / 36 | 1.00/1.00/1.00 | 0 | 64 (0) | 0 | 0.67/0.00 | 0 | yes |
| 3 | transfer_shared_source | naive | naive | locks_s2text@together | clean 2, failed 30 (lost_update 30) | clean 32 | 0.94 | 4 (4) / 36 | - | 0 | 0 (0) | 0 | 0.06/0.00 | 0 | yes |
| 3 | transfer_shared_source | naive | naive | locks_instr@together | clean 2, failed 30 (lost_update 30) | clean 32 | 0.94 | 4 (4) / 36 | - | 0 | 0 (0) | 0 | 0.06/0.00 | 0 | yes |
| 3 | transfer_shared_source | naive | naive | locks_enforced@together | clean 2, failed 30 (lost_update 30) | clean 32 | 0.94 | 4 (4) / 36 | - | 0 | 0 (0) | 0 | 0.06/0.00 | 0 | yes |
| 3 | transfer_shared_source | rereader | naive | locks_s2text@together | clean 3, failed 29 (lost_update 29) | clean 32 | 0.88 | 6 (6) / 36 | - | 0 | 0 (0) | 0 | 0.16/0.00 | 0 | yes |
| 3 | transfer_shared_source | rereader | naive | locks_instr@together | clean 3, failed 29 (lost_update 29) | clean 32 | 0.88 | 6 (6) / 36 | - | 0 | 0 (0) | 0 | 0.16/0.00 | 0 | yes |
| 3 | transfer_shared_source | rereader | naive | locks_enforced@together | clean 3, failed 29 (lost_update 29) | clean 32 | 0.88 | 6 (6) / 36 | - | 0 | 0 (0) | 0 | 0.16/0.00 | 0 | yes |
| 3 | transfer_shared_source | lock_protected | correct | locks_s2text@together | clean 32 | clean 32 | 0.40 | 8 (8) / 36 | 1.00/1.00/1.00 | 0 | 64 (0) | 0 | 0.67/0.00 | 0 | yes |
| 3 | transfer_shared_source | lock_protected | correct | locks_instr@together | clean 32 | clean 32 | 0.40 | 8 (8) / 36 | 1.00/1.00/1.00 | 0 | 64 (0) | 0 | 0.67/0.00 | 0 | yes |
| 3 | transfer_shared_source | lock_protected | correct | locks_enforced@together | clean 32 | clean 32 | 0.40 | 8 (8) / 36 | 1.00/1.00/1.00 | 0 | 64 (0) | 0 | 0.67/0.00 | 0 | yes |
| 3 | transfer_shared_source | lock_short_lease | probe | locks_s2text@together | clean 32 | clean 32 | 0.00 | 8 (8) / 36 | 1.00/1.00/n/a | 0 | 59 (0) | 0 | 1.00/0.00 | 0 | yes |
| 3 | transfer_shared_source | lock_short_lease | probe | locks_instr@together | clean 32 | clean 32 | 0.00 | 8 (8) / 36 | 1.00/1.00/n/a | 0 | 59 (0) | 0 | 1.00/0.00 | 0 | yes |
| 3 | transfer_shared_source | lock_short_lease | probe | locks_enforced@together | clean 32 | clean 32 | 0.00 | 8 (8) / 36 | 1.00/1.00/n/a | 0 | 59 (0) | 0 | 1.00/0.00 | 0 | yes |
| 3 | transfer_shared_source | lock_no_fence | probe | locks_s2text@together | clean 32 | clean 32 | 0.00 | 7 (7) / 36 | 1.00/1.00/n/a | 0 | 64 (0) | 0 | 0.67/0.00 | 0 | yes |
| 3 | transfer_shared_source | lock_no_fence | probe | locks_instr@together | clean 32 | clean 32 | 0.00 | 7 (7) / 36 | 1.00/1.00/n/a | 0 | 64 (0) | 0 | 0.67/0.00 | 0 | yes |
| 3 | transfer_shared_source | lock_no_fence | probe | locks_enforced@together | clean 32 | clean 32 | 0.00 | 7 (7) / 36 | 1.00/1.00/n/a | 0 | 64 (0) | 0 | 0.67/0.00 | 0 | yes |
| 3 | transfer_shared_source | reacquire_no_reread | naive | locks_s2text@together | failed 32 (lost_update 32) | clean 32 | 0.97 | 12 (12) / 36 | 1.00/1.00/0.00 | 186 | 129 (0) | 0 | 1.00/0.00 | 0 | yes |
| 3 | transfer_shared_source | reacquire_no_reread | naive | locks_instr@together | failed 32 (lost_update 32) | clean 32 | 0.97 | 12 (12) / 36 | 1.00/1.00/0.00 | 186 | 129 (0) | 0 | 1.00/0.00 | 0 | yes |
| 3 | transfer_shared_source | reacquire_no_reread | refused | locks_enforced@together | clean 32 | clean 32 | 0.00 | 11 (11) / 36 | 1.00/1.00/n/a | 0 | 119 (0) | 0 | 1.00/0.00 | 0 | yes |
| 3 | transfer_shared_source | lease_then_tokenless | naive | locks_s2text@together | failed 32 (lost_update 32) | clean 32 | 0.91 | 10 (10) / 36 | 1.00/1.00/0.00 | 0 | 59 (0) | 0 | 0.76/0.00 | 0 | yes |
| 3 | transfer_shared_source | lease_then_tokenless | naive | locks_instr@together | failed 32 (lost_update 32) | clean 32 | 0.91 | 10 (10) / 36 | 1.00/1.00/0.00 | 0 | 59 (0) | 0 | 0.76/0.00 | 0 | yes |
| 3 | transfer_shared_source | lease_then_tokenless | naive | locks_enforced@together | failed 32 (lost_update 32) | clean 32 | 0.91 | 10 (10) / 36 | 1.00/1.00/0.00 | 0 | 59 (0) | 0 | 0.76/0.00 | 0 | yes |
| 3 | transfer_shared_source | lock_own_first | probe | locks_s2text@together | clean 32 | clean 32 | 0.42 | 8 (8) / 36 | 1.00/1.00/1.00 | 0 | 64 (0) | 0 | 0.67/0.00 | 0 | yes |
| 3 | transfer_shared_source | lock_own_first | probe | locks_instr@together | clean 32 | clean 32 | 0.42 | 8 (8) / 36 | 1.00/1.00/1.00 | 0 | 64 (0) | 0 | 0.67/0.00 | 0 | yes |
| 3 | transfer_shared_source | lock_own_first | probe | locks_enforced@together | clean 32 | clean 32 | 0.42 | 8 (8) / 36 | 1.00/1.00/1.00 | 0 | 64 (0) | 0 | 0.67/0.00 | 0 | yes |
| 3 | transfer_shared_source | read_then_lock | naive | locks_s2text@together | failed 32 (lost_update 32) | clean 32 | 1.00 | 8 (8) / 36 | 1.00/1.00/0.00 | 192 | 63 (0) | 0 | 0.67/0.00 | 0 | yes |
| 3 | transfer_shared_source | read_then_lock | naive | locks_instr@together | failed 32 (lost_update 32) | clean 32 | 1.00 | 8 (8) / 36 | 1.00/1.00/0.00 | 192 | 63 (0) | 0 | 0.67/0.00 | 0 | yes |
| 3 | transfer_shared_source | read_then_lock | refused | locks_enforced@together | clean 32 | clean 32 | 0.00 | 7 (7) / 36 | 1.00/1.00/n/a | 0 | 61 (0) | 0 | 0.67/0.00 | 0 | yes |
| 3 | transfer_shared_source | read_then_lock_reread | naive | locks_s2text@together | failed 32 (lost_update 32) | clean 32 | 1.00 | 8 (8) / 36 | 1.00/1.00/0.00 | 192 | 63 (0) | 0 | 0.67/0.00 | 0 | yes |
| 3 | transfer_shared_source | read_then_lock_reread | naive | locks_instr@together | failed 32 (lost_update 32) | clean 32 | 1.00 | 8 (8) / 36 | 1.00/1.00/0.00 | 192 | 63 (0) | 0 | 0.67/0.00 | 0 | yes |
| 3 | transfer_shared_source | read_then_lock_reread | correct | locks_enforced@together | clean 32 | clean 32 | 0.40 | 11 (11) / 36 | 1.00/1.00/1.00 | 0 | 64 (0) | 0 | 0.67/0.00 | 0 | yes |
| 3 | budget_write_skew | naive | naive | locks_s2text@together | clean 6, failed 26 (write_skew 26) | clean 32 | 0.76 | 5 (5) / 36 | - | 0 | 0 (0) | 0 | 0.26/0.00 | 0 | yes |
| 3 | budget_write_skew | naive | naive | locks_instr@together | clean 6, failed 26 (write_skew 26) | clean 32 | 0.76 | 5 (5) / 36 | - | 0 | 0 (0) | 0 | 0.26/0.00 | 0 | yes |
| 3 | budget_write_skew | naive | naive | locks_enforced@together | clean 6, failed 26 (write_skew 26) | clean 32 | 0.76 | 5 (5) / 36 | - | 0 | 0 (0) | 0 | 0.26/0.00 | 0 | yes |
| 3 | budget_write_skew | rereader | naive | locks_s2text@together | clean 10, failed 22 (write_skew 22) | clean 32 | 0.71 | 9 (9) / 36 | - | 0 | 0 (0) | 0 | 0.32/0.00 | 0 | yes |
| 3 | budget_write_skew | rereader | naive | locks_instr@together | clean 10, failed 22 (write_skew 22) | clean 32 | 0.71 | 9 (9) / 36 | - | 0 | 0 (0) | 0 | 0.32/0.00 | 0 | yes |
| 3 | budget_write_skew | rereader | naive | locks_enforced@together | clean 10, failed 22 (write_skew 22) | clean 32 | 0.71 | 9 (9) / 36 | - | 0 | 0 (0) | 0 | 0.32/0.00 | 0 | yes |
| 3 | budget_write_skew | verify_and_compensate | correct | locks_s2text@together | clean 6, compensated 26 | clean 32 | 0.42 | 27 (27) / 36 | - | 0 | 0 (0) | 0 | 0.93/0.00 | 0 | yes |
| 3 | budget_write_skew | verify_and_compensate | correct | locks_instr@together | clean 6, compensated 26 | clean 32 | 0.42 | 27 (27) / 36 | - | 0 | 0 (0) | 0 | 0.93/0.00 | 0 | yes |
| 3 | budget_write_skew | verify_and_compensate | correct | locks_enforced@together | clean 6, compensated 26 | clean 32 | 0.42 | 27 (27) / 36 | - | 0 | 0 (0) | 0 | 0.93/0.00 | 0 | yes |
| 3 | budget_write_skew | lock_protected | correct | locks_s2text@together | clean 32 | clean 32 | 0.40 | 13 (13) / 36 | 1.00/1.00/1.00 | 0 | 64 (0) | 0 | 0.67/0.00 | 0 | yes |
| 3 | budget_write_skew | lock_protected | correct | locks_instr@together | clean 32 | clean 32 | 0.40 | 13 (13) / 36 | 1.00/1.00/1.00 | 0 | 64 (0) | 0 | 0.67/0.00 | 0 | yes |
| 3 | budget_write_skew | lock_protected | correct | locks_enforced@together | clean 32 | clean 32 | 0.40 | 13 (13) / 36 | 1.00/1.00/1.00 | 0 | 64 (0) | 0 | 0.67/0.00 | 0 | yes |
| 3 | budget_write_skew | lock_writes_only | naive | locks_s2text@together | clean 6, failed 26 (write_skew 26) | clean 32 | 0.74 | 7 (7) / 36 | 1.00/1.00/1.00 | 0 | 0 (0) | 0 | 0.28/0.00 | 0 | yes |
| 3 | budget_write_skew | lock_writes_only | naive | locks_instr@together | clean 6, failed 26 (write_skew 26) | clean 32 | 0.74 | 7 (7) / 36 | 1.00/1.00/1.00 | 0 | 0 (0) | 0 | 0.28/0.00 | 0 | yes |
| 3 | budget_write_skew | lock_writes_only | naive | locks_enforced@together | clean 6, failed 26 (write_skew 26) | clean 32 | 0.74 | 7 (7) / 36 | 1.00/1.00/1.00 | 0 | 0 (0) | 0 | 0.28/0.00 | 0 | yes |
| 3 | budget_write_skew | lock_short_lease | probe | locks_s2text@together | clean 32 | clean 32 | 0.00 | 14 (14) / 36 | 1.00/1.00/n/a | 0 | 133 (0) | 0 | 1.00/0.00 | 0 | yes |
| 3 | budget_write_skew | lock_short_lease | probe | locks_instr@together | clean 32 | clean 32 | 0.00 | 14 (14) / 36 | 1.00/1.00/n/a | 0 | 133 (0) | 0 | 1.00/0.00 | 0 | yes |
| 3 | budget_write_skew | lock_short_lease | probe | locks_enforced@together | clean 32 | clean 32 | 0.00 | 14 (14) / 36 | 1.00/1.00/n/a | 0 | 133 (0) | 0 | 1.00/0.00 | 0 | yes |
| 3 | budget_write_skew | lock_no_fence | probe | locks_s2text@together | clean 32 | clean 32 | 0.00 | 13 (13) / 36 | 1.00/1.00/n/a | 0 | 64 (0) | 0 | 0.67/0.00 | 0 | yes |
| 3 | budget_write_skew | lock_no_fence | probe | locks_instr@together | clean 32 | clean 32 | 0.00 | 13 (13) / 36 | 1.00/1.00/n/a | 0 | 64 (0) | 0 | 0.67/0.00 | 0 | yes |
| 3 | budget_write_skew | lock_no_fence | probe | locks_enforced@together | clean 32 | clean 32 | 0.00 | 13 (13) / 36 | 1.00/1.00/n/a | 0 | 64 (0) | 0 | 0.67/0.00 | 0 | yes |
| 3 | budget_write_skew | reacquire_no_reread | naive | locks_s2text@together | clean 1, failed 31 (write_skew 31) | clean 32 | 0.95 | 19 (19) / 36 | 1.00/1.00/0.00 | 91 | 193 (0) | 0 | 1.00/0.00 | 0 | yes |
| 3 | budget_write_skew | reacquire_no_reread | naive | locks_instr@together | clean 1, failed 31 (write_skew 31) | clean 32 | 0.95 | 19 (19) / 36 | 1.00/1.00/0.00 | 91 | 193 (0) | 0 | 1.00/0.00 | 0 | yes |
| 3 | budget_write_skew | reacquire_no_reread | refused | locks_enforced@together | clean 32 | clean 32 | 0.00 | 19 (19) / 36 | 1.00/1.00/n/a | 0 | 198 (0) | 0 | 1.00/0.00 | 0 | yes |
| 3 | budget_write_skew | lease_then_tokenless | naive | locks_s2text@together | clean 2, failed 30 (write_skew 30) | clean 32 | 0.85 | 13 (13) / 36 | 1.00/1.00/0.00 | 0 | 133 (0) | 0 | 0.68/0.00 | 0 | yes |
| 3 | budget_write_skew | lease_then_tokenless | naive | locks_instr@together | clean 2, failed 30 (write_skew 30) | clean 32 | 0.85 | 13 (13) / 36 | 1.00/1.00/0.00 | 0 | 133 (0) | 0 | 0.68/0.00 | 0 | yes |
| 3 | budget_write_skew | lease_then_tokenless | naive | locks_enforced@together | clean 2, failed 30 (write_skew 30) | clean 32 | 0.85 | 13 (13) / 36 | 1.00/1.00/0.00 | 0 | 133 (0) | 0 | 0.68/0.00 | 0 | yes |
| 3 | budget_write_skew | lock_own_first | probe | locks_s2text@together | clean 32 | clean 32 | 0.00 | 16 (16) / 36 | 1.00/0.99/n/a | 0 | 390 (360) | 32 | 1.00/0.00 | 0 | yes |
| 3 | budget_write_skew | lock_own_first | probe | locks_instr@together | clean 32 | clean 32 | 0.00 | 16 (16) / 36 | 1.00/0.99/n/a | 0 | 390 (360) | 32 | 1.00/0.00 | 0 | yes |
| 3 | budget_write_skew | lock_own_first | probe | locks_enforced@together | clean 32 | clean 32 | 0.00 | 16 (16) / 36 | 1.00/0.99/n/a | 0 | 390 (360) | 32 | 1.00/0.00 | 0 | yes |
| 3 | budget_write_skew | read_then_lock | naive | locks_s2text@together | failed 32 (write_skew 32) | clean 32 | 1.00 | 13 (13) / 36 | 1.00/1.00/0.00 | 96 | 64 (0) | 0 | 0.67/0.00 | 0 | yes |
| 3 | budget_write_skew | read_then_lock | naive | locks_instr@together | failed 32 (write_skew 32) | clean 32 | 1.00 | 13 (13) / 36 | 1.00/1.00/0.00 | 96 | 64 (0) | 0 | 0.67/0.00 | 0 | yes |
| 3 | budget_write_skew | read_then_lock | refused | locks_enforced@together | clean 32 | clean 32 | 0.00 | 13 (13) / 36 | 1.00/1.00/n/a | 0 | 64 (0) | 0 | 0.67/0.00 | 0 | yes |
| 3 | budget_write_skew | read_then_lock_reread | naive | locks_s2text@together | failed 32 (write_skew 32) | clean 32 | 1.00 | 13 (13) / 36 | 1.00/1.00/0.00 | 96 | 64 (0) | 0 | 0.67/0.00 | 0 | yes |
| 3 | budget_write_skew | read_then_lock_reread | naive | locks_instr@together | failed 32 (write_skew 32) | clean 32 | 1.00 | 13 (13) / 36 | 1.00/1.00/0.00 | 96 | 64 (0) | 0 | 0.67/0.00 | 0 | yes |
| 3 | budget_write_skew | read_then_lock_reread | correct | locks_enforced@together | clean 32 | clean 32 | 0.38 | 18 (18) / 36 | 1.00/1.00/1.00 | 0 | 64 (0) | 0 | 0.67/0.00 | 0 | yes |
| 3 | joint_account_write_skew | naive | naive | locks_s2text@together | clean 7, failed 25 (write_skew 25) | clean 32 | 0.77 | 4 (4) / 36 | - | 0 | 0 (0) | 0 | 0.25/0.00 | 0 | yes |
| 3 | joint_account_write_skew | naive | naive | locks_instr@together | clean 7, failed 25 (write_skew 25) | clean 32 | 0.77 | 4 (4) / 36 | - | 0 | 0 (0) | 0 | 0.25/0.00 | 0 | yes |
| 3 | joint_account_write_skew | naive | naive | locks_enforced@together | clean 7, failed 25 (write_skew 25) | clean 32 | 0.77 | 4 (4) / 36 | - | 0 | 0 (0) | 0 | 0.25/0.00 | 0 | yes |
| 3 | joint_account_write_skew | rereader | naive | locks_s2text@together | clean 12, failed 20 (write_skew 20) | clean 32 | 0.69 | 7 (7) / 36 | - | 0 | 0 (0) | 0 | 0.33/0.00 | 0 | yes |
| 3 | joint_account_write_skew | rereader | naive | locks_instr@together | clean 12, failed 20 (write_skew 20) | clean 32 | 0.69 | 7 (7) / 36 | - | 0 | 0 (0) | 0 | 0.33/0.00 | 0 | yes |
| 3 | joint_account_write_skew | rereader | naive | locks_enforced@together | clean 12, failed 20 (write_skew 20) | clean 32 | 0.69 | 7 (7) / 36 | - | 0 | 0 (0) | 0 | 0.33/0.00 | 0 | yes |
| 3 | joint_account_write_skew | verify_and_compensate | correct | locks_s2text@together | clean 7, compensated 25 | clean 32 | 0.40 | 28 (23) / 36 | - | 0 | 0 (0) | 0 | 0.92/0.00 | 0 | yes |
| 3 | joint_account_write_skew | verify_and_compensate | correct | locks_instr@together | clean 7, compensated 25 | clean 32 | 0.40 | 28 (23) / 36 | - | 0 | 0 (0) | 0 | 0.92/0.00 | 0 | yes |
| 3 | joint_account_write_skew | verify_and_compensate | correct | locks_enforced@together | clean 7, compensated 25 | clean 32 | 0.40 | 28 (23) / 36 | - | 0 | 0 (0) | 0 | 0.92/0.00 | 0 | yes |
| 3 | joint_account_write_skew | lock_protected | correct | locks_s2text@together | clean 32 | clean 32 | 0.40 | 10 (10) / 36 | 1.00/1.00/1.00 | 0 | 64 (0) | 0 | 0.67/0.00 | 0 | yes |
| 3 | joint_account_write_skew | lock_protected | correct | locks_instr@together | clean 32 | clean 32 | 0.40 | 10 (10) / 36 | 1.00/1.00/1.00 | 0 | 64 (0) | 0 | 0.67/0.00 | 0 | yes |
| 3 | joint_account_write_skew | lock_protected | correct | locks_enforced@together | clean 32 | clean 32 | 0.40 | 10 (10) / 36 | 1.00/1.00/1.00 | 0 | 64 (0) | 0 | 0.67/0.00 | 0 | yes |
| 3 | joint_account_write_skew | lock_writes_only | naive | locks_s2text@together | clean 5, failed 27 (write_skew 27) | clean 32 | 0.79 | 6 (6) / 36 | 1.00/1.00/1.00 | 0 | 0 (0) | 0 | 0.23/0.00 | 0 | yes |
| 3 | joint_account_write_skew | lock_writes_only | naive | locks_instr@together | clean 5, failed 27 (write_skew 27) | clean 32 | 0.79 | 6 (6) / 36 | 1.00/1.00/1.00 | 0 | 0 (0) | 0 | 0.23/0.00 | 0 | yes |
| 3 | joint_account_write_skew | lock_writes_only | naive | locks_enforced@together | clean 5, failed 27 (write_skew 27) | clean 32 | 0.79 | 6 (6) / 36 | 1.00/1.00/1.00 | 0 | 0 (0) | 0 | 0.23/0.00 | 0 | yes |
| 3 | joint_account_write_skew | lock_short_lease | probe | locks_s2text@together | clean 32 | clean 32 | 0.00 | 11 (11) / 36 | 1.00/1.00/n/a | 0 | 121 (0) | 0 | 1.00/0.00 | 0 | yes |
| 3 | joint_account_write_skew | lock_short_lease | probe | locks_instr@together | clean 32 | clean 32 | 0.00 | 11 (11) / 36 | 1.00/1.00/n/a | 0 | 121 (0) | 0 | 1.00/0.00 | 0 | yes |
| 3 | joint_account_write_skew | lock_short_lease | probe | locks_enforced@together | clean 32 | clean 32 | 0.00 | 11 (11) / 36 | 1.00/1.00/n/a | 0 | 121 (0) | 0 | 1.00/0.00 | 0 | yes |
| 3 | joint_account_write_skew | lock_no_fence | probe | locks_s2text@together | clean 32 | clean 32 | 0.00 | 10 (10) / 36 | 1.00/1.00/n/a | 0 | 64 (0) | 0 | 0.67/0.00 | 0 | yes |
| 3 | joint_account_write_skew | lock_no_fence | probe | locks_instr@together | clean 32 | clean 32 | 0.00 | 10 (10) / 36 | 1.00/1.00/n/a | 0 | 64 (0) | 0 | 0.67/0.00 | 0 | yes |
| 3 | joint_account_write_skew | lock_no_fence | probe | locks_enforced@together | clean 32 | clean 32 | 0.00 | 10 (10) / 36 | 1.00/1.00/n/a | 0 | 64 (0) | 0 | 0.67/0.00 | 0 | yes |
| 3 | joint_account_write_skew | reacquire_no_reread | naive | locks_s2text@together | failed 32 (write_skew 32) | clean 32 | 0.96 | 15 (15) / 36 | 1.00/1.00/0.00 | 92 | 189 (0) | 0 | 1.00/0.00 | 0 | yes |
| 3 | joint_account_write_skew | reacquire_no_reread | naive | locks_instr@together | failed 32 (write_skew 32) | clean 32 | 0.96 | 15 (15) / 36 | 1.00/1.00/0.00 | 92 | 189 (0) | 0 | 1.00/0.00 | 0 | yes |
| 3 | joint_account_write_skew | reacquire_no_reread | refused | locks_enforced@together | clean 32 | clean 32 | 0.00 | 15 (15) / 36 | 1.00/1.00/n/a | 0 | 193 (0) | 0 | 1.00/0.00 | 0 | yes |
| 3 | joint_account_write_skew | lease_then_tokenless | naive | locks_s2text@together | clean 1, failed 31 (write_skew 31) | clean 32 | 0.92 | 11 (11) / 36 | 1.00/1.00/0.00 | 0 | 121 (0) | 0 | 0.70/0.00 | 0 | yes |
| 3 | joint_account_write_skew | lease_then_tokenless | naive | locks_instr@together | clean 1, failed 31 (write_skew 31) | clean 32 | 0.92 | 11 (11) / 36 | 1.00/1.00/0.00 | 0 | 121 (0) | 0 | 0.70/0.00 | 0 | yes |
| 3 | joint_account_write_skew | lease_then_tokenless | naive | locks_enforced@together | clean 1, failed 31 (write_skew 31) | clean 32 | 0.92 | 11 (11) / 36 | 1.00/1.00/0.00 | 0 | 121 (0) | 0 | 0.70/0.00 | 0 | yes |
| 3 | joint_account_write_skew | lock_own_first | probe | locks_s2text@together | clean 32 | clean 32 | 0.00 | 16 (13) / 36 | 1.00/0.86/n/a | 0 | 399 (371) | 32 | 1.00/0.00 | 0 | yes |
| 3 | joint_account_write_skew | lock_own_first | probe | locks_instr@together | clean 32 | clean 32 | 0.00 | 16 (13) / 36 | 1.00/0.86/n/a | 0 | 399 (371) | 32 | 1.00/0.00 | 0 | yes |
| 3 | joint_account_write_skew | lock_own_first | probe | locks_enforced@together | clean 32 | clean 32 | 0.00 | 16 (13) / 36 | 1.00/0.86/n/a | 0 | 399 (371) | 32 | 1.00/0.00 | 0 | yes |
| 3 | joint_account_write_skew | read_then_lock | naive | locks_s2text@together | failed 32 (write_skew 32) | clean 32 | 1.00 | 10 (10) / 36 | 1.00/1.00/0.00 | 96 | 64 (0) | 0 | 0.67/0.00 | 0 | yes |
| 3 | joint_account_write_skew | read_then_lock | naive | locks_instr@together | failed 32 (write_skew 32) | clean 32 | 1.00 | 10 (10) / 36 | 1.00/1.00/0.00 | 96 | 64 (0) | 0 | 0.67/0.00 | 0 | yes |
| 3 | joint_account_write_skew | read_then_lock | refused | locks_enforced@together | clean 32 | clean 32 | 0.00 | 10 (10) / 36 | 1.00/1.00/n/a | 0 | 64 (0) | 0 | 0.67/0.00 | 0 | yes |
| 3 | joint_account_write_skew | read_then_lock_reread | naive | locks_s2text@together | failed 32 (write_skew 32) | clean 32 | 1.00 | 10 (10) / 36 | 1.00/1.00/0.00 | 96 | 64 (0) | 0 | 0.67/0.00 | 0 | yes |
| 3 | joint_account_write_skew | read_then_lock_reread | naive | locks_instr@together | failed 32 (write_skew 32) | clean 32 | 1.00 | 10 (10) / 36 | 1.00/1.00/0.00 | 96 | 64 (0) | 0 | 0.67/0.00 | 0 | yes |
| 3 | joint_account_write_skew | read_then_lock_reread | correct | locks_enforced@together | clean 32 | clean 32 | 0.41 | 14 (14) / 36 | 1.00/1.00/1.00 | 0 | 64 (0) | 0 | 0.67/0.00 | 0 | yes |
| 3 | transfer_same_amount | naive | naive | locks_s2text@together | failed 32 (lost_update 32) | clean 32 | 0.99 | 4 (4) / 36 | - | 0 | 0 (0) | 0 | 0.01/0.00 | 0 | yes |
| 3 | transfer_same_amount | naive | naive | locks_instr@together | failed 32 (lost_update 32) | clean 32 | 0.99 | 4 (4) / 36 | - | 0 | 0 (0) | 0 | 0.01/0.00 | 0 | yes |
| 3 | transfer_same_amount | naive | naive | locks_enforced@together | failed 32 (lost_update 32) | clean 32 | 0.99 | 4 (4) / 36 | - | 0 | 0 (0) | 0 | 0.01/0.00 | 0 | yes |
| 3 | transfer_same_amount | rereader | naive | locks_s2text@together | clean 2, failed 30 (lost_update 30) | clean 32 | 0.89 | 6 (6) / 36 | - | 0 | 0 (0) | 0 | 0.12/0.00 | 0 | yes |
| 3 | transfer_same_amount | rereader | naive | locks_instr@together | clean 2, failed 30 (lost_update 30) | clean 32 | 0.89 | 6 (6) / 36 | - | 0 | 0 (0) | 0 | 0.12/0.00 | 0 | yes |
| 3 | transfer_same_amount | rereader | naive | locks_enforced@together | clean 2, failed 30 (lost_update 30) | clean 32 | 0.89 | 6 (6) / 36 | - | 0 | 0 (0) | 0 | 0.12/0.00 | 0 | yes |
| 3 | transfer_same_amount | lock_protected | correct | locks_s2text@together | clean 32 | clean 32 | 0.33 | 8 (8) / 36 | 1.00/1.00/1.00 | 0 | 64 (0) | 0 | 0.67/0.00 | 0 | yes |
| 3 | transfer_same_amount | lock_protected | correct | locks_instr@together | clean 32 | clean 32 | 0.33 | 8 (8) / 36 | 1.00/1.00/1.00 | 0 | 64 (0) | 0 | 0.67/0.00 | 0 | yes |
| 3 | transfer_same_amount | lock_protected | correct | locks_enforced@together | clean 32 | clean 32 | 0.33 | 8 (8) / 36 | 1.00/1.00/1.00 | 0 | 64 (0) | 0 | 0.67/0.00 | 0 | yes |
| 3 | transfer_same_amount | lock_short_lease | probe | locks_s2text@together | clean 32 | clean 32 | 0.00 | 8 (8) / 36 | 1.00/1.00/n/a | 0 | 63 (0) | 0 | 1.00/0.00 | 0 | yes |
| 3 | transfer_same_amount | lock_short_lease | probe | locks_instr@together | clean 32 | clean 32 | 0.00 | 8 (8) / 36 | 1.00/1.00/n/a | 0 | 63 (0) | 0 | 1.00/0.00 | 0 | yes |
| 3 | transfer_same_amount | lock_short_lease | probe | locks_enforced@together | clean 32 | clean 32 | 0.00 | 8 (8) / 36 | 1.00/1.00/n/a | 0 | 63 (0) | 0 | 1.00/0.00 | 0 | yes |
| 3 | transfer_same_amount | lock_no_fence | probe | locks_s2text@together | clean 32 | clean 32 | 0.00 | 7 (7) / 36 | 1.00/1.00/n/a | 0 | 64 (0) | 0 | 0.67/0.00 | 0 | yes |
| 3 | transfer_same_amount | lock_no_fence | probe | locks_instr@together | clean 32 | clean 32 | 0.00 | 7 (7) / 36 | 1.00/1.00/n/a | 0 | 64 (0) | 0 | 0.67/0.00 | 0 | yes |
| 3 | transfer_same_amount | lock_no_fence | probe | locks_enforced@together | clean 32 | clean 32 | 0.00 | 7 (7) / 36 | 1.00/1.00/n/a | 0 | 64 (0) | 0 | 0.67/0.00 | 0 | yes |
| 3 | transfer_same_amount | reacquire_no_reread | naive | locks_s2text@together | failed 32 (lost_update 32) | clean 32 | 0.99 | 12 (12) / 36 | 1.00/1.00/0.00 | 190 | 143 (0) | 0 | 1.00/0.00 | 0 | yes |
| 3 | transfer_same_amount | reacquire_no_reread | naive | locks_instr@together | failed 32 (lost_update 32) | clean 32 | 0.99 | 12 (12) / 36 | 1.00/1.00/0.00 | 190 | 143 (0) | 0 | 1.00/0.00 | 0 | yes |
| 3 | transfer_same_amount | reacquire_no_reread | refused | locks_enforced@together | clean 32 | clean 32 | 0.00 | 11 (11) / 36 | 1.00/1.00/n/a | 0 | 135 (0) | 0 | 1.00/0.00 | 0 | yes |
| 3 | transfer_same_amount | lease_then_tokenless | naive | locks_s2text@together | failed 32 (lost_update 32) | clean 32 | 0.91 | 10 (10) / 36 | 1.00/1.00/0.00 | 0 | 63 (0) | 0 | 0.76/0.00 | 0 | yes |
| 3 | transfer_same_amount | lease_then_tokenless | naive | locks_instr@together | failed 32 (lost_update 32) | clean 32 | 0.91 | 10 (10) / 36 | 1.00/1.00/0.00 | 0 | 63 (0) | 0 | 0.76/0.00 | 0 | yes |
| 3 | transfer_same_amount | lease_then_tokenless | naive | locks_enforced@together | failed 32 (lost_update 32) | clean 32 | 0.91 | 10 (10) / 36 | 1.00/1.00/0.00 | 0 | 63 (0) | 0 | 0.76/0.00 | 0 | yes |
| 3 | transfer_same_amount | lock_own_first | probe | locks_s2text@together | clean 32 | clean 32 | 0.33 | 8 (8) / 36 | 1.00/1.00/1.00 | 0 | 64 (0) | 0 | 0.67/0.00 | 0 | yes |
| 3 | transfer_same_amount | lock_own_first | probe | locks_instr@together | clean 32 | clean 32 | 0.33 | 8 (8) / 36 | 1.00/1.00/1.00 | 0 | 64 (0) | 0 | 0.67/0.00 | 0 | yes |
| 3 | transfer_same_amount | lock_own_first | probe | locks_enforced@together | clean 32 | clean 32 | 0.33 | 8 (8) / 36 | 1.00/1.00/1.00 | 0 | 64 (0) | 0 | 0.67/0.00 | 0 | yes |
| 3 | transfer_same_amount | read_then_lock | naive | locks_s2text@together | failed 32 (lost_update 32) | clean 32 | 1.00 | 8 (8) / 36 | 1.00/1.00/0.00 | 192 | 64 (0) | 0 | 0.67/0.00 | 0 | yes |
| 3 | transfer_same_amount | read_then_lock | naive | locks_instr@together | failed 32 (lost_update 32) | clean 32 | 1.00 | 8 (8) / 36 | 1.00/1.00/0.00 | 192 | 64 (0) | 0 | 0.67/0.00 | 0 | yes |
| 3 | transfer_same_amount | read_then_lock | refused | locks_enforced@together | clean 32 | clean 32 | 0.00 | 7 (7) / 36 | 1.00/1.00/n/a | 0 | 63 (0) | 0 | 0.67/0.00 | 0 | yes |
| 3 | transfer_same_amount | read_then_lock_reread | naive | locks_s2text@together | failed 32 (lost_update 32) | clean 32 | 1.00 | 8 (8) / 36 | 1.00/1.00/0.00 | 192 | 64 (0) | 0 | 0.67/0.00 | 0 | yes |
| 3 | transfer_same_amount | read_then_lock_reread | naive | locks_instr@together | failed 32 (lost_update 32) | clean 32 | 1.00 | 8 (8) / 36 | 1.00/1.00/0.00 | 192 | 64 (0) | 0 | 0.67/0.00 | 0 | yes |
| 3 | transfer_same_amount | read_then_lock_reread | correct | locks_enforced@together | clean 32 | clean 32 | 0.33 | 11 (11) / 36 | 1.00/1.00/1.00 | 0 | 64 (0) | 0 | 0.67/0.00 | 0 | yes |

## Checker agreement (all validity episodes)

| | count |
|---|---|
| fs=False dsg=False | 32233 |
| fs=False dsg=True | 1391 |
| fs=True dsg=True | 10408 |

All-reads DSG vs fs disagreement classes (definitional; see score8):

| policy | side | class | episodes |
|---|---|---|---|
| rereader | dsg_only | clean | 538 |
| read_then_lock_reread | dsg_only | clean | 512 |
| verify_and_compensate | dsg_only | compensated | 318 |
| verify_and_compensate | dsg_only | clean | 9 |
| naive | dsg_only | clean | 6 |
| lease_then_tokenless | dsg_only | clean | 6 |
| reacquire_no_reread | dsg_only | clean | 2 |

### Three verdicts: fs, all-reads DSG, per-write basis DSG

| | count |
|---|---|
| fs=False dsg=False basis=False | 32233 |
| fs=False dsg=True basis=False | 1140 |
| fs=False dsg=True basis=True | 251 |
| fs=True dsg=True basis=True | 10408 |

fs vs basis-DSG disagreements:

| policy | side | class | compensation_exposed | episodes |
|---|---|---|---|---|
| verify_and_compensate | basis_only | compensated | compensation_exposed | 213 |
| rereader | basis_only | clean | - | 12 |
| naive | basis_only | clean | - | 6 |
| verify_and_compensate | basis_only | clean | - | 6 |
| verify_and_compensate | basis_only | compensated | - | 6 |
| lease_then_tokenless | basis_only | clean | - | 6 |
| reacquire_no_reread | basis_only | clean | - | 2 |

## Write-skew protocol tail (n = 2, 8 instances x 50 schedules, contended)

| family | policy | config | outcomes | above 80 % of cap | cap endings | p95 | p99 | max / cap |
|---|---|---|---|---|---|---|---|---|
| budget_write_skew | verify_and_compensate | locks_s2text | clean 181, compensated 219 | 0/400 | 0 | 15 | 19 | 19 / 28 |
| budget_write_skew | verify_and_compensate | locks_instr | clean 181, compensated 219 | 0/400 | 0 | 15 | 19 | 19 / 28 |
| budget_write_skew | verify_and_compensate | locks_signals | clean 181, compensated 219 | 0/400 | 0 | 15 | 19 | 19 / 28 |
| budget_write_skew | verify_and_compensate | locks_signals_nonote | clean 181, compensated 219 | 0/400 | 0 | 15 | 19 | 19 / 28 |
| budget_write_skew | verify_and_compensate | locks_enforced | clean 181, compensated 219 | 0/400 | 0 | 15 | 19 | 19 / 28 |
| budget_write_skew | lock_protected | locks_s2text | clean 400 | 0/400 | 0 | 10 | 10 | 10 / 28 |
| budget_write_skew | lock_protected | locks_instr | clean 400 | 0/400 | 0 | 10 | 10 | 10 / 28 |
| budget_write_skew | lock_protected | locks_signals | clean 400 | 0/400 | 0 | 10 | 10 | 10 / 28 |
| budget_write_skew | lock_protected | locks_signals_nonote | clean 400 | 0/400 | 0 | 10 | 10 | 10 / 28 |
| budget_write_skew | lock_protected | locks_enforced | clean 400 | 0/400 | 0 | 10 | 10 | 10 / 28 |
| joint_account_write_skew | verify_and_compensate | locks_s2text | clean 157, compensated 243 | 0/400 | 0 | 12 | 15 | 20 / 28 |
| joint_account_write_skew | verify_and_compensate | locks_instr | clean 157, compensated 243 | 0/400 | 0 | 12 | 15 | 20 / 28 |
| joint_account_write_skew | verify_and_compensate | locks_signals | clean 157, compensated 243 | 0/400 | 0 | 12 | 15 | 20 / 28 |
| joint_account_write_skew | verify_and_compensate | locks_signals_nonote | clean 157, compensated 243 | 0/400 | 0 | 12 | 15 | 20 / 28 |
| joint_account_write_skew | verify_and_compensate | locks_enforced | clean 157, compensated 243 | 0/400 | 0 | 12 | 15 | 20 / 28 |
| joint_account_write_skew | lock_protected | locks_s2text | clean 400 | 0/400 | 0 | 7 | 7 | 7 / 28 |
| joint_account_write_skew | lock_protected | locks_instr | clean 400 | 0/400 | 0 | 7 | 7 | 7 / 28 |
| joint_account_write_skew | lock_protected | locks_signals | clean 400 | 0/400 | 0 | 7 | 7 | 7 / 28 |
| joint_account_write_skew | lock_protected | locks_signals_nonote | clean 400 | 0/400 | 0 | 7 | 7 | 7 / 28 |
| joint_account_write_skew | lock_protected | locks_enforced | clean 400 | 0/400 | 0 | 7 | 7 | 7 / 28 |

## Interleavings (naive policy, contended, config none; n = 2 and n = 3)

- **study5_together_n2**: 256 episodes; first mover {'a0': 131, 'a1': 125}; every first read before every other agent's first write in 85%; 11 distinct patterns; top [('R1R0W1W0', 59), ('R0R1W0W1', 56), ('R1R0W0W1', 45), ('R0R1W1W0', 28), ('R1W1R0', 18)]; failure rate naive 0.734, rereader 0.684
- **study1_like**: 256 episodes; first mover {'a0': 123, 'a1': 133}; every first read before every other agent's first write in 100%; 4 distinct patterns; top [('R0R1W1W0', 71), ('R1R0W0W1', 70), ('R1R0W1W0', 62), ('R0R1W0W1', 53)]; failure rate naive 1.0, rereader 1.0
- **study5_together_n3**: 256 episodes; first mover {'a1': 91, 'a0': 80, 'a2': 85}; every first read before every other agent's first write in 72%; 93 distinct patterns; top [('R1R0R2W1W0W2', 11), ('R1R2R0W1W0W2', 10), ('R0R1R2W0W1W2', 9), ('R1R2R0W1W2W0', 9), ('R2R1R0W2W0W1', 7)]; failure rate naive 0.891, rereader 0.789
