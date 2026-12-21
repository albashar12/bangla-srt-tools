# bangla-srt-tools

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

```bash
pip install bangla-srt-tools
```

Or from source:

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
```

As a library:

```python
from bangla_srt_tools import clean_cues, parse_srt, render_srt, shift_cues

cues = parse_srt(open("input.srt", encoding="utf-8").read())
cues = shift_cues(clean_cues(cues), 1500)  # +1.5 seconds
open("output.srt", "w", encoding="utf-8").write(render_srt(cues))
```

## Roadmap

- [ ] Merge two subtitle files
- [ ] Split long caption lines for vertical video
- [ ] .vtt support

## License

MIT — see [LICENSE](LICENSE).
