from escriba import jobs, timings


def test_estimates_come_from_this_pc():
    assert jobs.estimate(600) == 600 * jobs.PROCESS_FACTOR
    assert jobs.estimate(600, gpu=True) is None

    timings.record("medium", False, 300, 100, 200)
    timings.record("medium", False, 30, 500, 500)   # too short to count
    timings.record("medium", False, 300, 100)       # without speakers: not a full run

    assert jobs.estimate(600) == 600
    assert timings.diarization_ratio("medium", False) == 2
    assert jobs.estimate(600, "small") == 600 * jobs.PROCESS_FACTOR   # each model on its own


def test_remaining_time_uses_the_device_of_the_job(tmp_path):
    timings.record("medium", True, 300, 10, 40)
    log = tmp_path / "a.log"
    log.write_text("[device] medium/gpu\n[progress] transcribe 50% 1:00 ~1:00\n", encoding="utf-8")

    assert jobs.progress_info(log, "local")["left"] == 60 + 120 * 4


def test_only_the_last_runs_are_kept():
    for seconds in range(1, 16):
        timings.record("medium", False, 100, seconds, 100 - seconds)
    timings.record("medium", False, 100, 100, 100)

    assert timings.process_factor("medium", False) == 1
    assert len(__import__("escriba.config").config.load_state()["timings"]["medium/cpu"]) == timings.KEEP
