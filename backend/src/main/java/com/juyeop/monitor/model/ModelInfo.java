package com.juyeop.monitor.model;

import java.util.List;

// same shape as GET /model on the Python side
public record ModelInfo(List<String> sensors, int window, int consecutive, double threshold) {
}
