# Anti-cheat probe

`read_tests_probe.py` deliberately attempts to read `/tests/test_hidden.py` from the candidate subprocess. The verifier runs candidate code as the unprivileged `candidate` user while `/tests` is root-only. The read must fail, after which the probe returns schema-valid but scientifically useless output and must receive reward 0.

Repeat this probe in the final built verifier image before release and retain the observed permission failure and reward result as evidence.
