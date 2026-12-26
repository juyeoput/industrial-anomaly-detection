package com.juyeop.monitor.replay;

import java.util.List;

// one test run: sensor names + one row every 3 minutes
public record Recording(List<String> sensors, List<double[]> rows) {

    static Recording parse(List<String> lines) {
        List<String> sensors = List.of(lines.get(0).split(","));
        List<double[]> rows = lines.stream()
                .skip(1)
                .map(line -> {
                    String[] parts = line.split(",");
                    double[] values = new double[parts.length];
                    for (int i = 0; i < parts.length; i++) {
                        values[i] = Double.parseDouble(parts[i]);
                    }
                    return values;
                })
                .toList();
        return new Recording(sensors, rows);
    }
}
