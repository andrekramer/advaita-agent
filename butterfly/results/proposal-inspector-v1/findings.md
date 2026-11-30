# Proposal inspector v1: live comparisons passed, saved records failed

30 November 2026. The first execution returned successfully from all nine paired
continuations and recorded its aggregate [summary](verification.json). The live
assertions compared native predictions, reviews and checkpoints, with 18,432
observations, 288 reviews and 54 paired restores.

**Final artifact validation found that `cases.jsonl.gz` is zero bytes.** The
[artifact hash](artifact_hashes.json) also records the hash of an empty file.
A successful live run and a matching hash do not establish that case evidence
was saved. This attempt is incomplete and is not the accepted documented result.
The exact cause of the empty artifact has not been established.

The original manifest, summary, empty case artifact, hashes and runner are
preserved. The independent deterministic [example](example.json) remains usable.
The adapter and its 16 contract fixtures are unchanged.

See the [recording correction](../../proposal_recording_correction.md) and
[corrected verification findings](../proposal-inspector-v2/findings.md). The new
wrapper reruns the same nine continuations, buffers the complete case payload,
and checks actual recovered case and segment counts before certifying success.
