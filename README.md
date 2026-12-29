# bangla-srt-tools

[![Tests](https://github.com/albashar12/bangla-srt-tools/actions/workflows/tests.yml/badge.svg)](https://github.com/albashar12/bangla-srt-tools/actions/workflows/tests.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Python 3.9+](https://img.shields.io/badge/python-3.9%2B-blue.svg)](pyproject.toml)

বাংলা ভিডিওর subtitle (.srt) পরিষ্কার আর ঠিক করার ছোট tool।
Clean and fix Bangla .srt subtitles: shift timing, Bangla digits,
strip formatting tags, renumber cues.

No dependencies. Python 3.9+.

## Why

Bangla video makers often get subtitles with English digits
(`2026` instead of `২০২৬`), HTML tags like `<i>` showing on
screen, or timing that drifts a second or two from the voice.
This tool fixes those three problems in one command.

## Install

From source:

```bash
git clone https://github.com/albashar12/bangla-srt-tools.git
cd bangla-srt-tools
pip install .
```

## Usage

```bash
# Clean digits/tags and shift everything 1.5 seconds later
bangla-srt-tools input.srt -o output.srt --shift 1.5

# Shift earlier, keep English digits
bangla-srt-tools input.srt -o output.srt --shift -0.8 --keep-english-digits

# Merge two subtitle files and wrap long lines for vertical video
bangla-srt-tools part1.srt --merge part2.srt --split 32 -o full.srt

# Export WebVTT for a web video player
bangla-srt-tools input.srt --vtt -o output.vtt
```

As a library:

```python
from bangla_srt_tools import clean_cues, parse_srt, render_srt, shift_cues

cues = parse_srt(open("input.srt", encoding="utf-8").read())
cues = shift_cues(clean_cues(cues), 1500)  # +1.5 seconds
open("output.srt", "w", encoding="utf-8").write(render_srt(cues))
```

## Roadmap

- [x] Merge two subtitle files
- [x] Split long caption lines for vertical video
- [x] .vtt (WebVTT) export
- [ ] .vtt import

## License

MIT — see [LICENSE](LICENSE).
