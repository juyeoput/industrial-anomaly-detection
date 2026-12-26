import numpy as np

from window_pca import BATCH, WindowPCA, make_windows


class WindowAE(WindowPCA):
    """Windowed autoencoder with the same interface as WindowPCA.

    Training needs PyTorch, but scoring is plain NumPy so the model server stays light.
    """

    def __init__(self, sensors, center, scale, weights, biases, threshold=None):
        self.sensors = list(sensors)
        self.center, self.scale = center, scale          # per-sensor standardization
        self.weights, self.biases = weights, biases      # one pair per linear layer
        self.threshold = threshold

    def _reconstruct(self, x):
        # 1040 -> 1024 -> 512 -> 1024 -> 1040, no ReLU right after the bottleneck
        w, b = self.weights, self.biases
        h = np.maximum(x @ w[0].T + b[0], 0)
        code = h @ w[1].T + b[1]
        h = np.maximum(code @ w[2].T + b[2], 0)
        return h @ w[3].T + b[3]

    def _errors(self, run):
        """(time, sensors) -> yield squared reconstruction errors per window, in chunks."""
        x = ((run - self.center) / self.scale).astype(np.float32)
        windows = make_windows(x)
        for i in range(0, len(windows), BATCH):
            w = windows[i:i + BATCH]
            yield (self._reconstruct(w) - w) ** 2

    def save(self, path):
        layers = {f"weight{i}": w for i, w in enumerate(self.weights)}
        layers.update({f"bias{i}": b for i, b in enumerate(self.biases)})
        np.savez_compressed(
            path, sensors=np.array(self.sensors), center=self.center, scale=self.scale,
            threshold=self.threshold, **layers)

    @classmethod
    def load(cls, path):
        d = np.load(path, allow_pickle=False)
        return cls(d["sensors"].tolist(), d["center"], d["scale"],
                   [d[f"weight{i}"] for i in range(4)], [d[f"bias{i}"] for i in range(4)],
                   float(d["threshold"]))
