# Changelog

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
