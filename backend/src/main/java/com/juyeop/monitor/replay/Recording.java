package com.juyeop.monitor.replay;

import java.util.List;

// one test run: sensor names + one row every 3 minutes
public record Recording(List<String> sensors, List<double[]> rows) {

    // 20 rows for one score, +2 because an alarm needs 3 scores in a row
    public static final int ROWS_NEEDED = 22;

    // the rows that end at the given sample (1-based)
    public List<double[]> rowsUpTo(int sample) {
        return rows.subList(sample - ROWS_NEEDED, sample);
    }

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
