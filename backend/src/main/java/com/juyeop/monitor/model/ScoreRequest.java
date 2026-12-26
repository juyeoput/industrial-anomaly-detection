package com.juyeop.monitor.model;

import java.util.List;

public record ScoreRequest(List<String> sensors, List<double[]> readings) {
}
