# Snapshot interleaving protocol

Prospective question: under an explicit atomic-page model, can acknowledging the version actually copied preserve final snapshot correctness while avoiding redundant final copies made by the thesis-style clear-before ordering?

The historical source is Peter Friedrich Klemperer’s *Efficient Hypervisor Based Malware Detection* (title May 2015, copyright 2014), especially the pre-copy mechanism and its clear-before-copy requirement. The full 141-page source and all six acquired upstream files were read before this protocol. The 2020 journal article was not acquired. The upstream patch is a historical stop-copy interface, not the tested pre-copy implementation.

## Frozen authored domain

One or two pages. Every page begins with guest value/version 0, an uncopied snapshot value -1 and dirty=true. Each page receives 0, 1 or 2 writes, advancing its value/version by one. Each page has exactly one background copy attempt: B begins, R atomically reads/copies that page, E completes. All interleavings satisfying B<R<E per page and W1<W2 per page are included. There is no further cross-page ordering. Every B/R/E is scheduled even if a write later makes it redundant. This fixes equal background copy budgets across methods. No selected examples or outcomes determine the cohort. No seed, natural workload, participants or hardware timing is involved.

## Methods

- **Clear-before**, bounded thesis-style baseline: clear dirty at B; copy current guest at R; no acknowledgment at E. A write always sets dirty. This preserves writes occurring during the copy, sometimes conservatively retaining a page whose latest value was already copied.
- **Clear-after**, intentionally faulty simple control: copy at R and clear dirty at E regardless of intervening writes. It tests whether the checker catches lost updates. It is not the author’s algorithm.
- **Version-ack**, proposed modeled extension: copy current value and its version at R; at E clear dirty only when the current write version equals the copied version, otherwise leave dirty. The comparison and flag update are a single serialized event. This assumes reliable version tracking and atomic acknowledgment; an implementation with separate unsynchronized check and clear is outside the guarantee.

After all background events the guest is paused, and every dirty page is copied once and cleaned. The published snapshot is then compared page-by-page with guest state. Background content is invalid for monitor use until that final barrier; cross-page consistency during background copying is not promised.

## Endpoints and decision

Primary safety endpoint: count of final mismatched pages, per case and method. Primary efficiency endpoint: total page copies (fixed background copies plus final dirty drain). Report paired version-ack versus clear-before counts of lower/equal/higher copies, restricted to cases where both are correct, alongside all safety outcomes. Also report final dirty pages, redundant drain pages whose snapshot already matches the guest, and event receipts. No wall-clock speed or memory bandwidth claim follows from fewer page copies. A useful positive result requires no version-ack mismatch anywhere in the sealed domain and at least one safe paired reduction; any mismatch defeats the bounded safety claim. Ties or no improvement are valid negative outcomes. No inferential intervals: exhaustive finite authored domain, not random sampling or a population estimate.

## Validation and stopping

Hash the input and protocol before the scorer exists or runs. Evaluate the entire fixed domain and retain raw records. Use a separate last-write/copy-history checker to reconstruct every event and final published state, without importing scorer logic. Include hand cases (no writes, write before read, write after read, interleaved pages), planted corrupted receipts, invalid trace rejection and replay determinism. Validate browser computations against saved records and inspect actual selected exports. Stop after the full cohort and planned checks; changes after outcomes are labeled deviations, not prospective claims.

## Boundaries

No real VM, kernel, QEMU patch, LibVMI execution, malware, DMA, CPU memory-order semantics, torn page reads or write-tracker failures. Version acknowledgment requires machinery whose overhead is unmeasured. This original finite state model does not reproduce thesis benchmark tables or establish new concurrency algorithms. The safe baseline is intentionally conservative; the faulty control is an illustrative mutation. Sources, assumptions and missing journal material remain visible beside the results.
