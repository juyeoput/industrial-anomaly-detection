package com.juyeop.monitor.replay;

import com.juyeop.monitor.model.ModelClient;
import com.juyeop.monitor.model.ScoreRequest;
import com.juyeop.monitor.model.ScoreResult;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.context.annotation.Configuration;
import org.springframework.scheduling.annotation.EnableScheduling;
import org.springframework.scheduling.annotation.Scheduled;
import org.springframework.stereotype.Service;

@Service
public class ReplayService {

    @Configuration
    @EnableScheduling
    static class SchedulingConfig {
    }

    private static final Logger log = LoggerFactory.getLogger(ReplayService.class);

    private final ModelClient modelClient;

    private String name;
    private Recording recording;
    private boolean running;
    private int sample;
    private Integer alarmSince;   // null while there is no alarm
    private ScoreResult latest;

    public ReplayService(ModelClient modelClient) {
        this.modelClient = modelClient;
    }

    public synchronized void start(String name, Recording recording) {
        this.name = name;
        this.recording = recording;
        this.sample = Recording.ROWS_NEEDED - 1;
        this.alarmSince = null;
        this.latest = null;
        this.running = true;
        log.info("replay started: {}", name);
    }

    public synchronized void stop() {
        running = false;
    }

    public synchronized ReplayStatus status() {
        return new ReplayStatus(name, running, sample, alarmSince, latest);
    }

    // moves one sample forward (= 3 minutes of plant time)
    @Scheduled(fixedDelayString = "${replay.interval-ms}")
    public synchronized void tick() {
        if (!running) {
            return;
        }
        int next = sample + 1;
        latest = modelClient.score(new ScoreRequest(recording.sensors(), recording.rowsUpTo(next)));
        sample = next;   // only after the call worked, so a failed call is retried

        if (latest.alarm() && alarmSince == null) {
            alarmSince = sample;
            log.info("ALARM at sample {}, check {}", sample, latest.topSensors());
        } else if (!latest.alarm() && alarmSince != null) {
            log.info("alarm cleared at sample {} (started at {})", sample, alarmSince);
            alarmSince = null;
        }

        if (sample >= recording.rows().size()) {
            running = false;
            log.info("replay finished: {}", name);
        }
    }
}
