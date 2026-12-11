from unittest.mock import Mock

import numpy as np
import pytest

from epicsdev import epicsdev


@pytest.fixture(autouse=True)
def reset_epicsdev_state():
    """Keep module-level state isolated between tests."""
    epicsdev.C_.PVs = {}
    epicsdev.C_.prefix = "test:"
    epicsdev._demo_sum.update({"points": 0, "time": 0.0})
    yield
    epicsdev.C_.PVs = {}
    epicsdev._demo_sum.update({"points": 0, "time": 0.0})


def test_publish_missing_pv_warns(capsys):
    epicsdev.publish("missing", 42)

    assert "PV missing not found" in capsys.readouterr().out


def test_publish_posts_value(monkeypatch):
    pv = Mock()
    pv.current.return_value = 1
    epicsdev.C_.PVs["test:value"] = pv
    monkeypatch.setattr(epicsdev.time, "time", lambda: 1234.5)

    epicsdev.publish("value", 2)

    pv.post.assert_called_once_with(2, timestamp=1234.5)


def test_publish_if_changed_skips_unchanged_value():
    pv = Mock()
    pv.current.return_value = 2
    epicsdev.C_.PVs["test:value"] = pv

    epicsdev.publish("value", 2, ifChanged=True)

    pv.post.assert_not_called()


def test_publish_if_changed_posts_changed_value(monkeypatch):
    pv = Mock()
    pv.current.return_value = 1
    epicsdev.C_.PVs["test:value"] = pv
    monkeypatch.setattr(epicsdev.time, "time", lambda: 1234.5)

    epicsdev.publish("value", 2, ifChanged=True)

    pv.post.assert_called_once_with(2, timestamp=1234.5)


def test_demo_main_executes_one_server_cycle(monkeypatch):
    """Cover the demo entry point while replacing network and loop dependencies."""
    pvs = {"test:PV": Mock()}
    server = Mock()
    init_epicsdev = Mock(return_value=pvs)

    monkeypatch.setattr(epicsdev, "init_epicsdev", init_epicsdev)
    monkeypatch.setattr(epicsdev, "demo_init", Mock())
    monkeypatch.setattr(epicsdev, "set_server", Mock())
    monkeypatch.setattr(epicsdev, "Server", Mock(return_value=server))
    monkeypatch.setattr(epicsdev, "init_server", Mock())
    monkeypatch.setattr(epicsdev, "pvv", Mock(return_value=1.0))
    monkeypatch.setattr(epicsdev, "serverState", Mock(return_value="Started"))
    monkeypatch.setattr(epicsdev, "demo_poll", Mock())
    monkeypatch.setattr(epicsdev, "sleep", Mock(return_value=True))
    monkeypatch.setattr(epicsdev, "cleanup_server", Mock())

    epicsdev.main(["-n", "4", "-d", "unit:", "-i", "7"], max_cycles=1)

    init_epicsdev.assert_called_once()
    assert init_epicsdev.call_args.args[0] == "unit:7:"
    epicsdev.demo_init.assert_called_once_with(4)
    epicsdev.set_server.assert_called_once_with("Start")
    epicsdev.Server.assert_called_once_with(providers=[pvs])
    epicsdev.init_server.assert_called_once_with(server)
    epicsdev.demo_poll.assert_called_once_with()
    epicsdev.sleep.assert_called_once_with()
    epicsdev.cleanup_server.assert_called_once_with(server)


def test_demo_poll_direct_execution(monkeypatch):
    """Execute demo_poll() and verify the generated waveform and image publications."""
    pv_values = {
        "recordLength": 4,
        "noiseLevel": 2.0,
        "c01VoltsPerDiv": 1.0,
        "c01Offset": 1.0,
    }
    monkeypatch.setattr(epicsdev, "pvv", lambda name: pv_values[name])
    monkeypatch.setattr(epicsdev.time, "time", lambda: 1234.5)
    monkeypatch.setattr(epicsdev, "timer", lambda: 100.0)
    rng = Mock()
    rng.random.return_value = np.array([0.0, 0.25, 0.5, 0.75])
    monkeypatch.setattr(epicsdev, "_demo_rng", rng)
    publish = Mock()
    monkeypatch.setattr(epicsdev, "publish", publish)

    epicsdev.demo_poll()

    assert publish.call_count == 5

    c01_waveform_call = publish.call_args_list[0]
    assert c01_waveform_call.args[0] == "c01Waveform"
    np.testing.assert_allclose(c01_waveform_call.args[1], [1.0, 1.5, 2.0, 2.5])
    assert c01_waveform_call.kwargs == {"t": 1234.5}

    waveform_call = publish.call_args_list[1]
    assert waveform_call.args[0] == "waveform"
    np.testing.assert_array_equal(waveform_call.args[1], [10.0, 15.0, 20.0, 25.0])

    peak_call = publish.call_args_list[2]
    assert peak_call.args == ("c01Peak2Peak", 1.5)

    mean_call = publish.call_args_list[3]
    assert mean_call.args == ("c01Mean", 1.75)

    image_call = publish.call_args_list[4]
    assert image_call.args[0] == "image"
    np.testing.assert_array_equal(image_call.args[1], np.array([[10, 15], [20, 25]], dtype="int16"))
    assert image_call.args[1].dtype == np.int16

    assert epicsdev._demo_sum["points"] == 4
