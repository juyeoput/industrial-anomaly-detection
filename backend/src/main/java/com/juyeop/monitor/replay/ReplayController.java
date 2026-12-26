package com.juyeop.monitor.replay;

import org.springframework.http.HttpStatus;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;
import org.springframework.web.server.ResponseStatusException;

import java.util.Set;

@RestController
public class ReplayController {

    private static final Set<String> MODELS = Set.of("pca", "ae");

    private final RecordingStore store;
    private final ReplayService replay;

    public ReplayController(RecordingStore store, ReplayService replay) {
        this.store = store;
        this.replay = replay;
    }

    @PostMapping("/api/replay/start")
    public ReplayStatus start(@RequestParam("recording") String name,
                              @RequestParam(value = "model", defaultValue = "pca") String model) {
        Recording recording = store.get(name);
        if (recording == null) {
            throw new ResponseStatusException(HttpStatus.NOT_FOUND, "no such recording");
        }
        if (!MODELS.contains(model)) {
            throw new ResponseStatusException(HttpStatus.BAD_REQUEST, "no such model");
        }
        replay.start(name, model, recording);
        return replay.status();
    }

    @PostMapping("/api/replay/stop")
    public ReplayStatus stop() {
        replay.stop();
        return replay.status();
    }

    @GetMapping("/api/replay/status")
    public ReplayStatus status() {
        return replay.status();
    }
}
