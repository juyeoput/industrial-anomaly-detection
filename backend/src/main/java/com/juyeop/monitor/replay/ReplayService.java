package com.juyeop.monitor.replay;

import com.juyeop.monitor.alarm.Alarm;
import com.juyeop.monitor.alarm.AlarmRepository;
import com.juyeop.monitor.model.ModelClient;
import com.juyeop.monitor.model.ScoreRequest;
import com.juyeop.monitor.model.ScoreResult;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.context.annotation.Configuration;
import org.springframework.scheduling.annotation.EnableScheduling;
import org.springframework.scheduling.annotation.Scheduled;
import org.springframework.stereotype.Service;

import java.util.ArrayList;
import java.util.List;
import java.util.stream.Collectors;

@Service
public class ReplayService {

    @Configuration
    @EnableScheduling
    static class SchedulingConfig {
    }

    private static final Logger log = LoggerFactory.getLogger(ReplayService.class);

    private final ModelClient modelClient;
    private final AlarmRepository alarms;

    private String name;
    private String model;
    private Recording recording;
    private boolean running;
    private int sample;
    private Alarm alarm;          // null while there is no alarm
    private ScoreResult latest;
    private final List<Double> history = new ArrayList<>();   // for the chart

    public ReplayService(ModelClient modelClient, AlarmRepository alarms) {
        this.modelClient = modelClient;
        this.alarms = alarms;
    }

    public synchronized void start(String name, String model, Recording recording) {
        this.name = name;
        this.model = model;
        this.recording = recording;
        this.sample = Recording.ROWS_NEEDED - 1;
        this.alarm = null;
        this.latest = null;
        history.clear();
        this.running = true;
        log.info("replay started: {} ({})", name, model);
    }

    public synchronized void stop() {
        running = false;
    }

    public synchronized ReplayStatus status() {
        Integer alarmSince = alarm == null ? null : alarm.getStartSample();
        return new ReplayStatus(name, model, running, sample, alarmSince, latest, List.copyOf(history));
    }

    // moves one sample forward (= 3 minutes of plant time)
    @Scheduled(fixedDelayString = "${replay.interval-ms}")
    public synchronized void tick() {
        if (!running) {
            return;
        }
        int next = sample + 1;
        latest = modelClient.score(new ScoreRequest(model, recording.sensors(), recording.rowsUpTo(next)));
        sample = next;   // only after the call worked, so a failed call is retried
        history.add(latest.scores().get(latest.scores().size() - 1));

        if (latest.alarm() && alarm == null) {
            alarm = alarms.save(new Alarm(name, model, sample, describe(latest)));
            log.info("ALARM at sample {}, check {}", sample, alarm.getTopSensors());
        } else if (!latest.alarm() && alarm != null) {
            alarm.clear(sample);
            alarms.save(alarm);
            log.info("alarm cleared at sample {}", sample);
            alarm = null;
        }

        if (sample >= recording.rows().size()) {
            running = false;
            log.info("replay finished: {}", name);
        }
    }

    private String describe(ScoreResult result) {
        return result.topSensors().stream()
                .map(s -> s.name() + " " + Math.round(s.share() * 100) + "%")
                .collect(Collectors.joining(", "));
    }
}
