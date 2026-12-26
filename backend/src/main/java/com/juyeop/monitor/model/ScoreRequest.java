package com.juyeop.monitor.model;

import java.util.List;

public record ScoreRequest(String model, List<String> sensors, List<double[]> readings) {
}
