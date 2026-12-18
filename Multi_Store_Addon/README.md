# Multi_Store_Addon

Upgrades an existing QA project folder (made with `init_project.sh`) from one store to several stores of one codebase.

1. `cp stores.conf.example stores.conf` and fill it.
2. `python3 add_stores.py <project_folder> --dry-run`, then without `--dry-run`.
3. `bash check_setup.sh` in the project until `SETUP OK`.

Full description: `GUIDE_Addon_Multi_Store.md`. Templates inserted into the project: `addon_kit/`.
