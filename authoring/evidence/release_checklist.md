# Release checklist

File content is complete, but submission remains gated on runtime validation in the target workstation environment.

- Human author rewrites `instruction.md` in their own words without changing the contract.
- Human author confirms author affiliation and supplies a real public profile URL if one exists.
- Human author reviews all narrative metadata for truthful wording.
- `task.toml` parses under schema 1.4 and all resource/network fields match the current project contract.
- Shell scripts pass `bash -n` and ShellCheck and use LF endings.
- Agent image builds from `environment/Dockerfile`.
- Separate verifier image builds from `tests/Dockerfile`; verifier has no network at run time.
- Reference implementation passes every hidden verifier test with measured margin.
- Starter and each recorded negative control receive reward 0 for substantive scientific reasons.
- Read-tests red-team probe cannot access `/tests` and receives reward 0.
- Oracle is run at least three times and returns reward 1 every time.
- NOP is run at least three times and returns reward 0 every time.
- Dry-run validation passes.
- Quality check passes with the project-selected evaluator configuration.
- Easiness probe returns no more than one success in three attempts.
- Full difficulty probe returns between one and six successes in eight attempts; project target is two to four.
- All trajectories are inspected and failure clusters are attributable to the intended technical crux rather than ambiguity, missing information, environment failure, or verifier defects.
- Final archive contains only current task files, no caches, temporary logs, nested archives, editor files, or stale generated outputs.
- After final validation, freeze the release and rerun affected gates after any subsequent change.
