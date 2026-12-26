package com.juyeop.monitor.replay;

import com.juyeop.monitor.model.ModelClient;
import com.juyeop.monitor.model.ScoreRequest;
import com.juyeop.monitor.model.ScoreResult;
import org.springframework.http.HttpStatus;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;
import org.springframework.web.server.ResponseStatusException;

@RestController
public class ScoreController {

    // 20 rows for one score, +2 because an alarm needs 3 scores in a row
    private static final int ROWS_NEEDED = 22;

    private final RecordingStore store;
    private final ModelClient modelClient;

    public ScoreController(RecordingStore store, ModelClient modelClient) {
        this.store = store;
        this.modelClient = modelClient;
    }

    // e.g. /api/score?recording=fault6&sample=200
    @GetMapping("/api/score")
    public ScoreResult score(@RequestParam("recording") String name,
                             @RequestParam("sample") int sample) {
        Recording recording = store.get(name);
        if (recording == null) {
            throw new ResponseStatusException(HttpStatus.NOT_FOUND, "no such recording");
        }
        if (sample < ROWS_NEEDED || sample > recording.rows().size()) {
            throw new ResponseStatusException(HttpStatus.BAD_REQUEST, "sample out of range");
        }
        var rows = recording.rows().subList(sample - ROWS_NEEDED, sample);
        return modelClient.score(new ScoreRequest(recording.sensors(), rows));
    }
}
