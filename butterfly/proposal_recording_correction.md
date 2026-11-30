# Proposal compatibility recording correction

30 November 2026, after the first compatibility execution and before rerunning.

All nine v1 live paired comparisons returned successfully and produced aggregate
counts. Final filesystem inspection found that `cases.jsonl.gz` was zero bytes;
the v1 artifact hash also describes that empty file. The run therefore does not
provide the promised saved case evidence. Its manifest, empty artifact, summary,
hashes and original runner are retained. The exact cause of the empty file has
not been established. Do not infer record completeness from a valid hash alone.

The v2 wrapper reuses the exact original `run_pair`, acquisition, inputs and
schedules. It changes recording only: collect completed cases in memory, publish
a complete compressed payload without a descriptor held open during the long
replay, read the saved pathname back, and require nine recovered cases and 288
companion segments before certifying success. Reconcile costs and assessments
from those recovered cases. Freeze the wrapper and this correction in a new
output directory. Native code, adapter, contract tests and selection rules are
unchanged. Verify persisted artifacts in a separate process after completion.

The wrapper must reject an empty compressed file and a valid but empty gzip
payload. Both lack the nine required case records. Repeat all nine continuations;
the failed recording is not a reason to alter scientific or compatibility criteria.
