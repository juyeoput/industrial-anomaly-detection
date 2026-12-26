package com.juyeop.monitor.replay;

import org.springframework.core.io.Resource;
import org.springframework.core.io.support.PathMatchingResourcePatternResolver;
import org.springframework.stereotype.Component;

import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.util.HashMap;
import java.util.Map;

@Component
public class RecordingStore {

    private final Map<String, Recording> recordings = new HashMap<>();

    // load everything once at startup, the files are small
    public RecordingStore() throws IOException {
        var resolver = new PathMatchingResourcePatternResolver();
        for (Resource file : resolver.getResources("classpath:recordings/*.csv")) {
            String name = file.getFilename().replace(".csv", "");
            String text = file.getContentAsString(StandardCharsets.UTF_8);
            recordings.put(name, Recording.parse(text.lines().toList()));
        }
    }

    public Recording get(String name) {
        return recordings.get(name);
    }
}
