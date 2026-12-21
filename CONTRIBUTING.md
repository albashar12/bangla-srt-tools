# Contributing

Thanks for helping improve bangla-srt-tools!

## Reporting a problem

If a subtitle file is cleaned or shifted incorrectly, open an
issue with a small sample .srt (a few cues is enough), the command
you ran, what you got, and what you expected.

## Pull requests

1. Fork the repo and create a branch.
2. Make your change and add or update tests in `test_bangla_srt_tools.py`.
3. Run `pytest` and make sure everything passes.
4. Open a pull request describing the change.

## Development setup

```bash
git clone https://github.com/albashar12/bangla-srt-tools.git
cd bangla-srt-tools
pip install -e . pytest
pytest
```
