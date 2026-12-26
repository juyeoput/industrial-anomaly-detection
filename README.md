# Industrial Anomaly Detection for Process Monitoring

A web service that watches 52 process sensors, raises an alarm when the plant drifts from normal operation, and shows which sensors to check first.

**Live site:** https://monitor.juyeoplee.com — choose a recording and press *Start replay*.

The site replays simulation recordings from the Tennessee Eastman Process (TEP) dataset. It is not connected to a real plant. Recordings cover normal operation and 17 fault types; faults 3, 9 and 15 are not included because they are not detected.

<img width="3351" height="1762" alt="monitor" src="https://github.com/user-attachments/assets/19b70d7e-221e-4a92-afac-7ea69f3b01a5" />

## Results

Test data: all 20 fault types, 90 runs each, plus 500 fault-free runs.

| Metric | Value |
| --- | ---: |
| Detection recall, all 20 faults | **81.5%** |
| Detection recall, excluding faults 3, 9, 15 | 95.8% |
| False alarms on normal operation | 0.52 per day |
| Median time to alarm, excluding faults 3, 9, 15 | 33 minutes |

Recall is the share of faulty samples (3 minutes each) during which the alarm is on. Faults 3, 9 and 15 barely change the sensor readings, and no model tested here detected them (below 1%).

## What it does

- Replays a recording as a live sensor stream
- Plots the anomaly score against the alarm threshold
- Switches between the PCA model and an autoencoder, to compare them on the same recording
- Raises an alarm after 3 consecutive readings above the threshold
- Lists the 3 sensors that deviate most (where to look first, not a root-cause diagnosis)
- Stores the alarm history in a database

## Architecture
<img width="2400" height="600" alt="architecture" src="https://github.com/user-attachments/assets/6040fd71-7200-4135-9be0-f0cfb7f71ebc" />

The model runs in its own service. A new model can replace the current one without changes to the backend or the UI, as long as the scoring API stays the same.

## Tech stack

| Layer | Technology |
| --- | --- |
| Frontend | React 19, TypeScript, Vite |
| Backend | Java 25, Spring Boot 4, Spring Data JPA |
| Model server | Python, FastAPI, NumPy |
| Database | PostgreSQL 18 |
| Experiments | PyTorch, scikit-learn, pandas |
| Infrastructure | Docker Compose, Nginx, Caddy (HTTPS), AWS EC2 |

## Model

The default detector is a **windowed PCA** model. The last 20 readings (1 hour) of all 52 sensors form a 1,040-value vector. PCA fitted on normal operation keeps 95% of the variance (462 components), and the reconstruction error is the anomaly score.

**Why this model**

- **Accuracy at a usable alarm rate.** It had the fewest false alarms of the final candidates while matching their recall within 0.6 points.
- **Temporal context.** Scoring one hour of data instead of a single reading raised recall from 61.1% to 78.7% (PCA, 90% variance).
- **Explainability.** The reconstruction error splits by sensor, which gives operators a place to start checking.
- **Light to operate.** Inference needs only NumPy, with no GPU or deep learning runtime.

## Evaluation protocol

- Train/validation split by simulation run, so samples from one run never appear on both sides
- Threshold set on fault-free validation runs only, for at most 0.5 false alarms per day
- An alarm requires 3 consecutive readings above the threshold
- Model selection on faulty runs 1–45, confirmation on runs 46–90

## Model selection

### Input window

| Model | Input | Recall |
| --- | --- | ---: |
| Autoencoder | 1 reading | 60.5% |
| PCA | 1 reading | 61.1% |
| Autoencoder | 20 readings | 71.7% |
| PCA, 90% variance | 20 readings | 78.7% |

### Autoencoder capacity

Recall on runs 46–90 for windowed autoencoders by bottleneck size:

| AE 64 | AE 128 | AE 256 | AE 384 | PCA 95% |
| ---: | ---: | ---: | ---: | ---: |
| 72.2% | 72.9% | 75.5% | 79.5% | 81.6% |

### Final candidates

The acceptance criterion was fixed in advance: higher recall than PCA on the selection runs without more false alarms.

| Model | Recall | False alarms / day | Fault 10 | Fault 16 |
| --- | ---: | ---: | ---: | ---: |
| AE 512 | 82.1% | 0.58 | 84.7% | 92.4% |
| AE 768 | 82.0% | 0.69 | 89.9% | 95.5% |
| **PCA 95% (default)** | 81.5% | **0.52** | 77.7% | 88.8% |

Neither autoencoder met the criterion, so PCA stays the default. AE 512 raises slightly more false alarms than PCA (0.58 vs 0.52 per day), but it is better on fault 10 (84.7% vs 77.7%) and fault 16 (92.4% vs 88.8%). It can be selected on the site.

## Earlier baselines and compression

The first iteration scored single readings with a threshold at a 5% false positive rate. These figures use a looser criterion and are **not comparable** with the results above.

| Model | Precision | Recall | F1 |
| --- | ---: | ---: | ---: |
| Isolation Forest | 0.996 | 0.460 | 0.629 |
| Autoencoder | 0.987 | 0.661 | 0.792 |

- 15% pruning combined with dynamic quantization reduced the autoencoder's stored size by about 43%.
- Compression shifts the error distribution, so the threshold has to be recalibrated after any model change.
- A 5% false positive rate means about 24 flagged readings per day on a healthy plant, which led to the stricter protocol.

## Limitations

- Simulation data only. Performance on a real plant is unknown.
- Faults 3, 9 and 15 are not detected.
- The system reports that something is wrong and where to look, not which fault it is.
- Several models were compared on the same test runs, so the final numbers may be slightly optimistic.
- The site is shared: all visitors see and control the same replay.

## Roadmap

- Reduce false alarms of the wide autoencoder, and try 1D-CNN / LSTM autoencoders
- Fault type classification
- Automated tests and deployment with GitHub Actions
- Document search (RAG) for the sensors named in an alarm

## Run it locally

Requires Docker.

```bash
git clone https://github.com/juyeoput/industrial-anomaly-detection.git
cd industrial-anomaly-detection
docker compose up --build -d
```

Open http://localhost:3000. The trained models (`model/window_pca.npz`, `model/window_ae.npz`) are included.

To retrain, download the [TEP dataset](https://www.kaggle.com/datasets/averkij/tennessee-eastman-process-simulation-dataset), place the four CSV files in `data/`, then:

```bash
pip install -r requirements.txt
python model/train_window_pca.py
python model/train_window_ae.py
```

## Repository

```text
model/          anomaly detection models and training
api/            FastAPI model server and tests
backend/        Spring Boot API, replay and alarm history
frontend/       React monitoring screen
eda/            process and fault analysis
optimization/   bottleneck, operation and KPI analysis
compose.yaml    runs all four services
```

## Team

| Member | Background | Responsibility |
| --- | --- | --- |
| **Juyeop (Jay) Lee** | Computer Science | Anomaly detection models and evaluation, model server, backend, frontend, Docker and AWS deployment |
| **Yoonseo Nam** | Chemical Engineering | Process domain analysis, fault scenario documents, statistical validation (`eda/`) |
| **Hyeonbeom Kim** | Industrial Engineering | Bottleneck analysis, operation strategy, OEE and energy KPI analysis (`optimization/`) |
