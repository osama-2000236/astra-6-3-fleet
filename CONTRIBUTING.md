# Contributing to Astra 6.3 Fleet

Thanks for helping improve the skill.

## Before opening a pull request

- Explain the user problem and the workflow it affects.
- Keep changes focused and preserve existing provider behavior.
- Update the relevant reference file when changing routing or provider options.
- Run `python -m py_compile scripts/team.py`.
- Run `python -m unittest discover -s tests -v`.
- Exercise roster changes with a temporary `ASTRA_FLEET_HOME` directory.
- Do not include credentials, tokens, private code, or provider secrets.

For new routing rules, include the model capability evidence or a reproducible task result that motivated the change.
