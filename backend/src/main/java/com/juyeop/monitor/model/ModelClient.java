package com.juyeop.monitor.model;

import org.springframework.beans.factory.annotation.Value;
import org.springframework.http.MediaType;
import org.springframework.http.client.SimpleClientHttpRequestFactory;
import org.springframework.stereotype.Component;
import org.springframework.web.client.RestClient;

import java.time.Duration;

@Component
public class ModelClient {

    private final RestClient restClient;

    public ModelClient(@Value("${model-server.url}") String baseUrl) {
        // Plain HTTP/1.1 client. The default JDK client tries an HTTP/2 upgrade,
        // which uvicorn doesn't handle well.
        var factory = new SimpleClientHttpRequestFactory();
        factory.setConnectTimeout(Duration.ofSeconds(2));
        factory.setReadTimeout(Duration.ofSeconds(5));

        this.restClient = RestClient.builder()
                .baseUrl(baseUrl)
                .requestFactory(factory)
                .build();
    }

    public ModelInfo info() {
        return restClient.get()
                .uri("/model")
                .retrieve()
                .body(ModelInfo.class);
    }

    public ScoreResult score(ScoreRequest request) {
        return restClient.post()
                .uri("/score")
                .contentType(MediaType.APPLICATION_JSON)
                .body(request)
                .retrieve()
                .body(ScoreResult.class);
    }
}
