package com.juyeop.monitor.model;

import com.fasterxml.jackson.annotation.JsonProperty;

import java.util.List;

public record ScoreResult(List<Double> scores,
                          double threshold,
                          boolean alarm,
                          @JsonProperty("top_sensors") List<SensorShare> topSensors) {

    public record SensorShare(String name, double share) {
    }
}
