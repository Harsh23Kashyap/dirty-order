# Dirty Order findings

Version acknowledgment preserved the final snapshot in all 37,835 authored atomic-page interleavings while using fewer page copies than clear-before in 13,891 cases. It tied in 23,944 cases and used more copies in none. The thesis-style clear-before baseline also had zero mismatches. The deliberately faulty clear-after control had final mismatches in 18,540 cases.

These are finite-domain counts, not workload rates, hardware speedups or a novel algorithm claim. The extension assumes reliable write versions, atomic page reads, atomic compare-and-clear acknowledgment and a final paused dirty drain. Tracking costs, DMA, torn reads, weak memory ordering and real hypervisor scheduling are untested. Neither QEMU nor LibVMI was executed.

Case 898 is a concrete two-page example: clear-before uses four copies and preserves both pages; version acknowledgment uses three and preserves both; the faulty control uses two but leaves one stale page. Page 0 is written after its read, so its copied version must be refreshed. Page 1 is written before its read, so acknowledging the version actually read avoids a conservative extra copy.

The full historical dissertation was read before protocol and cohort sealing. The journal article was not acquired. Its 2020 bibliographic identity remains separate. The small historical upstream snapshot patch was inspected but does not implement the thesis pre-copy mechanism; our baseline is a bounded original model of the described ordering requirement.

An independent event-position checker verified all 113,505 method results, totaling 680,985 scalar/final-page fields. A factorial formula independently confirmed the cohort size, with no duplicate traces. Five hand cases, six malformed cases and five planted field corruptions passed. Same-environment replay reproduced the results and summary bytes. The actual website JavaScript executed in Node agrees with every saved result and all 1,315,377 Python event states by a common receipt hash. Node execution is separate from actual Chrome interaction testing.
