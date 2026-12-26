# Cycle 03 resource and supervision review 001

Date: 2026-12-21. Status: preparation-only resource review. Candidate inputs and answer-bearing stress artifacts were not opened or executed.

## Reproduced evidence

The answer-free maximum-shape serializer check passed on this host with Python 3.9.6. It wrote 1,077,936 synthetic placeholder witness rows of 420 bytes each, 452,733,120 bytes total, and verified the resulting digest `ed69ae4b52da22cb932595d79af11a2ba2e2bcb4e61591610a4143deba450fad`. The temporary output was removed. The pre-run free-space reading was 44,646,400,000 bytes.

The check accepted the 448-byte row boundary and the exact reserve/total boundary. It rejected one-over row, row-count, per-file, total-evidence, and non-row-reserve controls while retaining partial output and an `INCOMPLETE` receipt. Its 2 GiB threshold accepted the exact minimum and rejected one byte below. The calculated complete-evidence upper bound is 555,217,408 bytes, below the 640 MiB package ceiling of 671,088,640 bytes by 115,871,232 bytes. This arithmetic includes 1,089,528 bounded rows at 448 bytes and the separate 64 MiB reserve for inputs, certificates, manifests, receipts, and other non-row artifacts.

The answer-free execution-guard check also passed. It covered clock-gap and regression controls, a dual-clock deadline, process-group stop and leader reaping, partial preservation and an `INCOMPLETE` receipt, continuous stdout/stderr draining, bounded diagnostics, fail-closed log limits, inherited file-size/file-count/CPU limits, deterministic hash seed, sampled process-group RSS, and fail-closed RSS termination. Its temporary artifacts were removed.

The reviewed helper hashes were:

- `scripts/check-finite-lineage-resource-shape.py` — `7ca9c957ac9c069a24f76de52b83675d7b31abd47f36677a728f9897d3adc7d9`
- `scripts/check-finite-lineage-execution-guard.py` — `08020b30a22999c83196278c35c5d55d196c02dfbcfc2e898b07dbc9eb2fdc85`

## Disposition and limits

The proposed byte, row, free-space, non-row reserve, and stop-before-cap limits are internally consistent for the registered finite inventory. They are accepted as preparation protocol ceilings. This is not an execution resource allocation or an assertion that all host failure modes are controlled.

Aggregate memory enforcement on this macOS host is sampled process-group RSS. The host cannot impose the Linux cgroups v2 memory ceiling or finite `RLIMIT_AS`. A separate 55-case answer-free Linux synthetic check has passed with its configured cgroups v2 limit, but that does not demonstrate behavior for every future writer or environment. Real persistent data-space exhaustion, metadata exhaustion, host suspension, power loss, and a failure while recording a terminal receipt remain untested. The preallocated 16 KiB receipt reserve cannot guarantee metadata capacity.

Before any later authorized execution decision, a separate preflight must inspect the exact frozen inputs and writer build, confirm the target host and its actual controls, check output and free-space bounds, and confirm supervision and receipt paths. Source/input freeze, test registration, resource allocation, the actual pre-execution checkpoint, and any research run remain open and require separate authorization.

The resource obligation is complete at the preparation-design level only. No candidate data, outcomes, or scientific conclusions were produced.
