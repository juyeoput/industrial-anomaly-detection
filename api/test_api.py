"""API tests with a tiny synthetic model, so no TEP data is needed.

Run from the repository root: python -m pytest api
"""
import numpy as np
import pytest
from fastapi.testclient import TestClient

from main import create_app          # also puts model/ on the import path
from window_pca import WindowPCA

SENSORS = ["a", "b", "c"]


def normal_run(seed, length=200):
    rng = np.random.default_rng(seed)
    base = rng.standard_normal(length)
    return np.stack([base, 2 * base, -base], axis=1) + 0.1 * rng.standard_normal((length, 3))


@pytest.fixture(scope="module")
def client(tmp_path_factory):
    model = WindowPCA.fit([normal_run(i) for i in range(5)], SENSORS)
    model.threshold = float(model.score(normal_run(10)).max()) * 1.5
    path = tmp_path_factory.mktemp("model") / "model.npz"
    model.save(path)
    return TestClient(create_app(path))


def post(client, readings, sensors=SENSORS):
    return client.post("/score", json={"sensors": sensors, "readings": readings.tolist()})


def test_normal_data_raises_no_alarm(client):
    body = post(client, normal_run(20, 22)).json()
    assert body["alarm"] is False
    assert len(body["scores"]) == 3


def test_broken_sensor_raises_alarm_and_ranks_first(client):
    readings = normal_run(21, 22)
    readings[:, 1] += 20
    body = post(client, readings).json()
    assert body["alarm"] is True
    assert body["top_sensors"][0]["name"] == "b"


def test_column_order_does_not_matter(client):
    readings = normal_run(22, 22)
    same = post(client, readings).json()["scores"]
    swapped = post(client, readings[:, [2, 0, 1]], ["c", "a", "b"]).json()["scores"]
    assert swapped == pytest.approx(same)


def test_bad_input_is_rejected(client):
    assert post(client, normal_run(23, 19)).status_code == 422
    assert post(client, normal_run(23, 22), ["a", "b", "x"]).status_code == 422
    assert post(client, normal_run(23, 22)[:, :2]).status_code == 422
