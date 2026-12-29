import pytest

from bangla_srt_tools import (
    clean_cues, main, merge_cues, parse_srt, render_srt, render_vtt,
    shift_cues, split_long_lines,
)

SAMPLE = """1
00:00:01,000 --> 00:00:03,500
<i>আজ 2026 সাল</i>

2
00:00:04,000 --> 00:00:06,000
দ্বিতীয় লাইন 123
"""


def test_parse_and_render_roundtrip():
    cues = parse_srt(SAMPLE)
    assert len(cues) == 2
    assert cues[0].start_ms == 1000
    assert cues[0].end_ms == 3500
    assert "00:00:01,000 --> 00:00:03,500" in render_srt(cues)


def test_shift_cues():
    cues = shift_cues(parse_srt(SAMPLE), 1500)
    assert cues[0].start_ms == 2500
    assert cues[1].end_ms == 7500


def test_shift_clamps_at_zero():
    # First cue shifts entirely before zero and is dropped; the
    # second is clamped to start at zero.
    cues = shift_cues(parse_srt(SAMPLE), -5000)
    assert len(cues) == 1
    assert cues[0].start_ms == 0
    assert cues[0].end_ms == 1000


def test_clean_cues_bangla_digits_and_tags():
    cues = clean_cues(parse_srt(SAMPLE))
    assert cues[0].text == "আজ ২০২৬ সাল"
    assert cues[1].text == "দ্বিতীয় লাইন ১২৩"


def test_clean_cues_can_keep_english_digits():
    cues = clean_cues(parse_srt(SAMPLE), bangla_digits=False)
    assert "2026" in cues[0].text


def test_cli(tmp_path, capsys):
    source = tmp_path / "in.srt"
    source.write_text(SAMPLE, encoding="utf-8")
    assert main([str(source), "--shift", "1"]) == 0
    out = capsys.readouterr().out
    assert "00:00:02,000 --> 00:00:04,500" in out
    assert "২০২৬" in out

def test_merge_cues_sorted():
    first = parse_srt(SAMPLE)
    second = shift_cues(parse_srt(SAMPLE), 10000)
    merged = merge_cues(second, first)
    assert [cue.start_ms for cue in merged] == [1000, 4000, 11000, 14000]


def test_split_long_lines():
    cues = parse_srt("1\n00:00:01,000 --> 00:00:03,000\n" + "শব্দ " * 20 + "\n")
    split = split_long_lines(cues, max_chars=20)
    assert all(len(line) <= 20 for line in split[0].text.splitlines())
    assert split[0].start_ms == 1000


def test_parse_srt_with_bom():
    cues = parse_srt("\ufeff" + SAMPLE)
    assert len(cues) == 2
    assert cues[0].start_ms == 1000


def test_parse_srt_flexible_timestamps():
    # Some tools emit 1-digit hours and a dot before milliseconds.
    cues = parse_srt("1\n0:00:01.500 --> 0:00:03.000\nহাই\n")
    assert cues[0].start_ms == 1500
    assert cues[0].end_ms == 3000
    assert "00:00:01,500 --> 00:00:03,000" in render_srt(cues)


def test_parse_srt_rejects_cue_ending_before_start():
    with pytest.raises(ValueError):
        parse_srt("1\n00:00:03,000 --> 00:00:02,000\nউল্টো\n")


def test_split_long_lines_rejects_bad_width():
    with pytest.raises(ValueError):
        split_long_lines(parse_srt(SAMPLE), max_chars=0)


def test_parse_srt_rejects_impossible_timestamp():
    with pytest.raises(ValueError):
        parse_srt("1\n00:99:99,000 --> 00:99:99,500\nx\n")


def test_parse_srt_short_or_missing_millis():
    cues = parse_srt("1\n00:00:01,5 --> 00:00:02\nx\n")
    assert cues[0].start_ms == 1500
    assert cues[0].end_ms == 2000


def test_split_long_lines_keeps_words_whole():
    # Breaking inside a Bangla word tears conjuncts apart.
    word = "ক্ষত্রিয়ক্ষত্রিয়ক্ষত্রিয়"
    cues = parse_srt(f"1\n00:00:01,000 --> 00:00:03,000\n{word}\n")
    split = split_long_lines(cues, max_chars=5)
    assert split[0].text == word


def test_render_vtt():
    vtt = render_vtt(parse_srt(SAMPLE))
    assert vtt.startswith("WEBVTT\n")
    assert "00:00:01.000 --> 00:00:03.500" in vtt


def test_cli_vtt_and_bad_shift(tmp_path, capsys):
    source = tmp_path / "in.srt"
    source.write_text(SAMPLE, encoding="utf-8")
    assert main([str(source), "--vtt"]) == 0
    assert capsys.readouterr().out.startswith("WEBVTT")
    with pytest.raises(SystemExit):
        main([str(source), "--shift", "nan"])
