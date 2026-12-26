package com.juyeop.monitor.alarm;

import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RestController;

import java.util.List;

@RestController
public class AlarmController {

    private final AlarmRepository alarms;

    public AlarmController(AlarmRepository alarms) {
        this.alarms = alarms;
    }

    // newest first
    @GetMapping("/api/alarms")
    public List<Alarm> recent() {
        return alarms.findTop50ByOrderByIdDesc();
    }
}
