# Contributing

Thanks for contributing to the Tiangang AI Dify provider plugin.

## Development setup

1. Python 3.12.
2. Install the Dify plugin SDK:
   ```bash
   pip install -r requirements.txt
   ```
3. Run the static and unit tests:
   ```bash
   TIANGANG_SKIP_NETWORK=1 python3 -m unittest discover -s tests -v
   ```

## Pull requests

- Keep the plugin package reproducible: do not hand-edit files inside `dist/`.
- When changing models or capabilities, update the model YAML, `_position.yaml`,
  both READMEs and `tests/helpers.py` in the same change.
- Include the test command and its result in the PR description.
- Do not commit credentials, local paths, caches or build artifacts.

## Reporting issues

Open a GitHub issue with:

- Dify version
- Plugin version
- The exact error message and `req_id` (if available)
- Steps to reproduce

For security issues, contact support@tiangangaitp.com instead of opening a
public issue.
