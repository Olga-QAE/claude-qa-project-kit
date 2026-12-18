## Multi-store runs
One `{{PFX}}-env-runner` call per store x environment. Pass the STORE code, environment, checklist, test data and the run-log path with the store tag (`RUN_<ticket>_<ENV>_<STORE>_<DD-MM>.md`).
Run the reference store first; if its smoke fails, do not start the other stores. Audit every log with `{{PFX}}-run-auditor` separately. Details: skill `{{PFX}}-stores`.
