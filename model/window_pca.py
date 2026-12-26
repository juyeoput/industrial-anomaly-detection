import numpy as np

WINDOW = 20        # samples per window (3 min x 20 = 1 hour)
CONSECUTIVE = 3    # exceedances in a row needed to raise an alarm
BATCH = 2000       # chunk size, to limit memory use


def make_windows(x):
    """(time, sensors) -> (time-19, sensors*20). Row i covers samples i to i+19."""
    view = np.lib.stride_tricks.sliding_window_view(x, WINDOW, axis=0)
    return view.reshape(len(view), -1)


class WindowPCA:
    def __init__(self, sensors, center, scale, mean, components, threshold=None):
        self.sensors = list(sensors)
        self.center, self.scale = center, scale          # per-sensor standardization
        self.mean, self.components = mean, components    # PCA
        self.threshold = threshold

    @classmethod
    def fit(cls, runs, sensors, variance=0.95):
        """runs: list of normal runs, each a (time, sensors) array."""
        rows = np.concatenate(runs)
        center, scale = rows.mean(axis=0), rows.std(axis=0)
        scale[scale == 0] = 1.0

        size = len(sensors) * WINDOW
        n, total, cross = 0, np.zeros(size), np.zeros((size, size))
        for run in runs:
            w = make_windows(((run - center) / scale).astype(np.float32)).astype(np.float64)
            n += len(w)
            total += w.sum(axis=0)
            cross += w.T @ w
        mean = total / n
        values, vectors = np.linalg.eigh(cross / n - np.outer(mean, mean))
        values, vectors = values[::-1], vectors[:, ::-1]
        k = int(np.searchsorted(np.cumsum(values) / values.sum(), variance)) + 1
        return cls(sensors, center, scale,
                   mean.astype(np.float32), vectors[:, :k].astype(np.float32))

    def _errors(self, run):
        """(time, sensors) -> yield squared reconstruction errors per window, in chunks."""
        x = ((run - self.center) / self.scale).astype(np.float32)
        windows = make_windows(x)
        for i in range(0, len(windows), BATCH):
            w = windows[i:i + BATCH] - self.mean
            yield (w - (w @ self.components) @ self.components.T) ** 2

    def score(self, run):
        """Anomaly scores. The first score belongs to the 20th sample."""
        return np.concatenate([e.mean(axis=1) for e in self._errors(run)])

    def top_sensors(self, recent, k=3):
        """The k most deviating sensors in the last 20 samples, as (name, share of error)."""
        error = next(self._errors(recent[-WINDOW:]))[0]
        per_sensor = error.reshape(len(self.sensors), WINDOW).mean(axis=1)
        share = per_sensor / per_sensor.sum()
        order = np.argsort(share)[::-1][:k]
        return [(self.sensors[i], float(share[i])) for i in order]

    def save(self, path):
        np.savez_compressed(
            path, sensors=np.array(self.sensors), center=self.center, scale=self.scale,
            mean=self.mean, components=self.components, threshold=self.threshold)

    @classmethod
    def load(cls, path):
        d = np.load(path, allow_pickle=False)
        return cls(d["sensors"].tolist(), d["center"], d["scale"],
                   d["mean"], d["components"], float(d["threshold"]))


def alarms(scores, threshold):
    """(runs, time) scores -> True after CONSECUTIVE exceedances in a row."""
    over = scores > threshold
    out = over.copy()
    for k in range(1, CONSECUTIVE):
        out[:, k:] &= over[:, :-k]
        out[:, :k] = False
    return out


def alarms_per_day(scores, threshold):
    """Number of new alarms per day."""
    a = alarms(scores, threshold)
    starts = (a[:, 1:] & ~a[:, :-1]).sum() + a[:, 0].sum()
    return starts / (scores.size * 3 / 60 / 24)


def find_threshold(scores, per_day):
    """Lower the threshold until just before alarms exceed per_day."""
    best = scores.max()
    for t in np.quantile(scores, np.linspace(1, 0.5, 2000)):
        if alarms_per_day(scores, t) > per_day:
            break
        best = t
    return float(best)
