# uses a small fake model, no TEP data needed
import numpy as np
import pytest
from fastapi.testclient import TestClient

from main import create_app          # also puts model/ on the import path
from window_ae import WindowAE
from window_pca import WINDOW, WindowPCA

SENSORS = ["a", "b", "c"]


def normal_run(seed, length=200):
    rng = np.random.default_rng(seed)
    base = rng.standard_normal(length)
    return np.stack([base, 2 * base, -base], axis=1) + 0.1 * rng.standard_normal((length, 3))


def fake_autoencoder():
    # untrained weights, only used to check that the right model is picked
    rng = np.random.default_rng(0)
    sizes = [len(SENSORS) * WINDOW, 8, 4, 8, len(SENSORS) * WINDOW]
    weights = [rng.standard_normal((out, inp)).astype(np.float32) * 0.1 for inp, out in zip(sizes, sizes[1:])]
    biases = [np.zeros(out, dtype=np.float32) for out in sizes[1:]]
    return WindowAE(SENSORS, np.zeros(3), np.ones(3), weights, biases, threshold=123.0)


@pytest.fixture(scope="module")
def client(tmp_path_factory):
    model = WindowPCA.fit([normal_run(i) for i in range(5)], SENSORS)
    model.threshold = float(model.score(normal_run(10)).max()) * 1.5
    folder = tmp_path_factory.mktemp("model")
    model.save(folder / "pca.npz")
    fake_autoencoder().save(folder / "ae.npz")
    return TestClient(create_app(folder / "pca.npz", folder / "ae.npz"))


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


def test_model_can_be_selected(client):
    body = {"sensors": SENSORS, "readings": normal_run(24, 22).tolist()}
    assert client.post("/score", json={**body, "model": "ae"}).json()["threshold"] == 123.0
    assert client.post("/score", json=body).json()["threshold"] != 123.0
    assert client.post("/score", json={**body, "model": "xyz"}).status_code == 422
