# Changelog

## 0.4.0 — 2026-12-29

- WebVTT export: `render_vtt()` and CLI `--vtt` write .vtt for web
  video players (the roadmap item).
- `parse_srt()` rejects impossible timestamps such as
  `00:99:99,000` instead of silently converting them, and accepts
  1–2 digit milliseconds (`,5` = 500 ms) or none at all, which
  some subtitle tools emit.
- `shift_cues()` drops a cue shifted entirely before zero instead
  of leaving a broken zero-length cue at 00:00:00,000; a partially
  shifted cue still clamps to zero.
- `split_long_lines()` no longer breaks inside a word, so Bangla
  conjuncts (ক্ষ, ত্র) are never torn apart; a single word longer
  than the limit stays whole on its own line.
- CLI: `--shift nan`/`inf` is rejected, and an unwritable output
  path errors cleanly instead of a traceback.

## 0.3.0 — 2026-12-26

- `parse_srt()` accepts files with a UTF-8 BOM, 1-digit hours
  (`0:00:01,000`), and a dot before milliseconds
  (`00:00:01.000`) — shapes other subtitle tools emit.
- `parse_srt()` raises ValueError for a cue that ends before it
  starts, instead of silently keeping the broken timing.
- `split_long_lines()` validates `max_chars`; CLI `--split 0`
  now errors instead of being silently ignored.
- CLI: `--version` flag.

## 0.2.0 — 2026-12-22

- `merge_cues()` and `--merge` to combine subtitle files.
- `split_long_lines()` and `--split` to wrap long caption lines.
- README badges and more examples.

## 0.1.0 — 2026-12-22

- First release: parse/render .srt, shift timing, clean Bangla digits and HTML tags, CLI.
