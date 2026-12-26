package com.juyeop.monitor.alarm;

import jakarta.persistence.Entity;
import jakarta.persistence.GeneratedValue;
import jakarta.persistence.GenerationType;
import jakarta.persistence.Id;

import java.time.Instant;

// one row per alarm
@Entity
public class Alarm {

    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;

    private String recording;
    private String model;          // empty for alarms saved before the model could be chosen
    private int startSample;
    private Integer endSample;     // null if it never cleared
    private String topSensors;     // e.g. "xmv_3 44%, xmeas_1 39%"
    private Instant createdAt;

    protected Alarm() {
    }

    public Alarm(String recording, String model, int startSample, String topSensors) {
        this.recording = recording;
        this.model = model;
        this.startSample = startSample;
        this.topSensors = topSensors;
        this.createdAt = Instant.now();
    }

    public void clear(int sample) {
        this.endSample = sample;
    }

    public Long getId() {
        return id;
    }

    public String getRecording() {
        return recording;
    }

    public String getModel() {
        return model;
    }

    public int getStartSample() {
        return startSample;
    }

    public Integer getEndSample() {
        return endSample;
    }

    public String getTopSensors() {
        return topSensors;
    }

    public Instant getCreatedAt() {
        return createdAt;
    }
}
