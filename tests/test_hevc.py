"""Regression coverage for the fork's persisted HEVC quality flags."""

import pytest

from sickchill import common
from sickchill.common import Quality


@pytest.mark.parametrize(
    "height,source,codec,expected",
    [
        (720, "HDTV", "x265", Quality.HEVC),
        (1080, "HDTV", "H.265", Quality.FULLHEVC),
        (720, "WEB-DL", "HEVC", Quality.HEVCWEBDL),
        (1080, "WEBRip", "h265", Quality.FULLHEVCWEBDL),
        (2160, "WEB-DL", "x265", Quality.UHD_4K_HEVC),
        (4320, "WEB-DL", "HEVC", Quality.UHD_8K_HEVC),
        (1080, "WEB-DL", "x264", Quality.FULLHDWEBDL),
        (720, "HDTV", "h264", Quality.HDTV),
    ],
)
def test_hevc_sources(monkeypatch, height, source, codec, expected):
    name = f"Show.S01E02.{height}p.{source}.{codec}-GROUP.mkv"
    guess = {"screen_size": f"{height}p", "source": "Web" if source.startswith("WEB") else source}
    assert Quality.scene_quality(name) == expected
    assert Quality.nameQuality(name, guess=guess) == expected
    assert Quality.quality_from_guess({**guess, "video_codec": codec}) == expected
    monkeypatch.setattr(common, "video_screen_size", lambda _: (0, height))
    assert Quality.qualityFromFileMeta(name) == expected


def test_saved_hevc_preferences():
    allowed = [Quality.HEVC, Quality.FULLHEVC, Quality.HEVCWEBDL]
    preferred = [Quality.FULLHEVCWEBDL, Quality.UHD_4K_HEVC, Quality.UHD_8K_HEVC]
    saved = (7 << 15) | (7 << 40)
    assert Quality.combineQualities(allowed, preferred) == saved
    assert Quality.splitQuality(saved) == (allowed, preferred)
    for quality in allowed + preferred:
        status = Quality.compositeStatus(common.DOWNLOADED, quality)
        assert Quality.splitCompositeStatus(status) == (common.DOWNLOADED, quality)
    for preset in (common.HEVC720P, common.HEVC1080P, common.UHD_4K_HEVC, common.UHD_8K_HEVC):
        assert preset in common.qualityPresets
        assert common.qualityPresetStrings[preset]
