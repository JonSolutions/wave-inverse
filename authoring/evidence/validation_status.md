# Validation status

## Verified locally without the final container runtime

- `task.toml` parses under schema 1.4 and declares `mathematical-sciences` / `applied-mathematics`.
- The field display name in `subcategory` is `Applied Mathematics & Scientific Computing`.
- Agent networking is public. The verifier is separate and no-network.
- Python sources compile without syntax errors.
- Shell entrypoints pass shell syntax checks and use LF line endings.
- `instruction.md` contains the exact required 14400-second closing sentence once, at the end of the file.
- Agent-visible material contains the public input example but no latent-truth file, hidden seed list, verifier code, or reference solution.
- The reference implementation passes all eight scientific recovery families in direct semantic execution.
- The starter implementation passes zero of the tested recovery families.
- The greedy joint negative control passes zero of the tested recovery families.
- The static-label joint negative control passes zero of the tested recovery families.
- The hardest observed reference margin in the eight-case suite is still inside every published acceptance threshold. On seed 9127, assignment accuracy is about 0.978, non-clutter source-assignment F1 about 0.987, and clutter F1 about 0.931.


## Submission-structure fixes applied after portal preflight

The portal preflight reported two Dockerfile structure problems in the prior candidate. This revision addresses both without changing the scientific contract or difficulty:

- The verifier image now explicitly creates `/app` before artifact transfer so the declared `/app/waveinv` artifact has a valid parent directory.
- Pip retry and timeout settings are now expressed through `PIP_DEFAULT_TIMEOUT` and `PIP_RETRIES` environment variables. Every package named in each `pip install` command remains pinned with `==`, so the static dependency checker does not misinterpret option values as unpinned packages.

These are packaging/build fixes only. The portal structure check still needs to be rerun on this exact archive before the candidate is treated as structure-clean.

## External/runtime gates still required before upload

- Run the optional Phase-1 idea checker and retain its response.
- Build the final agent image from `environment/Dockerfile`.
- Build the final separate verifier image from `tests/Dockerfile`.
- Run `tests/test.sh` through the verifier image and confirm reward 1 plus CTRF for the reference solution.
- Run the sealed read-probe and confirm the candidate cannot read `/tests` and receives reward 0.
- Run Oracle at least three times and require reward 1 every time.
- Run NOP at least three times and require reward 0 every time.
- Run Harbor dry-run validation and the project quality check.
- Run the three-attempt easiness probe and the eight-attempt full difficulty probe.
- Inspect model trajectories and verify that failures come from the intended coupled inverse-problem crux rather than ambiguity, missing tools, or verifier defects.
- After the human author rewrites the instruction and narrative metadata, rerun all contract and runtime checks affected by those edits.

The archive is a submission candidate until these external gates pass. It should not be represented as a validated release before those checks complete.
