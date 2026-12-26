package com.juyeop.monitor.replay;

import com.juyeop.monitor.model.ScoreResult;

// what the screen needs to know about the current replay
public record ReplayStatus(String recording,
                           boolean running,
                           int sample,
                           Integer alarmSince,
                           ScoreResult latest) {
}
