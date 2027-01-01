import asyncio

import pytest

from freefall.audio.sources import resample, wav_chunks, write_wav


@pytest.mark.parametrize("rates", [(0, 16000), (16000, 0), (-1, 16000), (16000, -1), (0, 0)])
def test_resample_rejects_nonpositive_rates(rates):
    with pytest.raises(ValueError, match="sample rates"):
        resample(b"\x00\x00", *rates)


@pytest.mark.parametrize("destination", [16000, 24000])
def test_resample_rejects_partial_samples_even_at_same_rate(destination):
    with pytest.raises(ValueError, match="whole samples"):
        resample(b"\x00", 16000, destination)


def test_wav_chunks_rejects_nonpositive_duration(tmp_path):
    async def collect():
        return [chunk async for chunk in wav_chunks(tmp_path / "unused.wav", chunk_ms=0)]

    with pytest.raises(ValueError, match="duration"):
        asyncio.run(collect())


def test_wav_chunks_at_low_sample_rate_still_yields_whole_samples(tmp_path):
    path = tmp_path / "slow.wav"
    write_wav(path, b"\x01\x00\x02\x00", 10)

    async def collect():
        return [chunk async for chunk in wav_chunks(path, realtime=False, chunk_ms=30)]

    assert asyncio.run(collect()) == [(b"\x01\x00", 10), (b"\x02\x00", 10)]
