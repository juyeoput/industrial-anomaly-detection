package com.juyeop.monitor.model;

import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RestController;

@RestController
public class ModelController {

    private final ModelClient modelClient;

    public ModelController(ModelClient modelClient) {
        this.modelClient = modelClient;
    }

    @GetMapping("/api/model")
    public ModelInfo model() {
        return modelClient.info();
    }
}
