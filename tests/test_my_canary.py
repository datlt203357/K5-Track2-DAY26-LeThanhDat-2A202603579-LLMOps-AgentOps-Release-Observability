from lab.canary import StickyRouter


def test_existing_session_is_bucketed_only_once(monkeypatch):
    router = StickyRouter()
    router.set_percent(50)
    buckets = iter([49])
    monkeypatch.setattr(router, "bucket", lambda session_id: next(buckets))
    assert router.assign("open-ticket") == "canary"
    assert router.assign("open-ticket") == "canary"


def test_ramp_only_changes_new_sessions(monkeypatch):
    router = StickyRouter()
    buckets = {"early": 4, "boundary": 5, "middle": 24, "late": 49}
    monkeypatch.setattr(router, "bucket", buckets.__getitem__)

    router.set_percent(5)
    assert router.assign("early") == "canary"
    assert router.assign("boundary") == "stable"
    router.set_percent(25)
    assert router.assign("boundary") == "stable"
    assert router.assign("middle") == "canary"
    assert router.assign("late") == "stable"
    router.set_percent(50)
    assert router.assign("late") == "stable"
    router.end_session("late")
    assert router.assign("late") == "canary"


def test_abort_drains_only_active_canaries():
    router = StickyRouter()
    assert router.assign("original") == "stable"
    router.set_percent(100)
    for session in ("z", "closed", "a"):
        assert router.assign(session) == "canary"
    router.end_session("closed")

    assert router.abort() == ["a", "z"]
    assert router.canary_percent == 0
    assert router.assign("a") == "canary"
    assert router.assign("original") == "stable"
    router.set_percent(100)
    assert router.assign("new") == "stable"
    router.end_session("a")
    assert router.assign("a") == "stable"
    assert router.abort() == ["z"]
