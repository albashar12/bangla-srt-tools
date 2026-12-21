from bangla_srt_tools import clean_cues, main, parse_srt, render_srt, shift_cues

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
    cues = shift_cues(parse_srt(SAMPLE), -5000)
    assert cues[0].start_ms == 0
    assert cues[0].end_ms == 0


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
