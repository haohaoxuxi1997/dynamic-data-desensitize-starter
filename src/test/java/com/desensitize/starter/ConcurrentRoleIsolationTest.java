package com.desensitize.starter;

import static org.assertj.core.api.Assertions.assertThat;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.get;

import java.util.ArrayList;
import java.util.List;
import java.util.concurrent.Callable;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;
import java.util.concurrent.Future;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.autoconfigure.web.servlet.AutoConfigureMockMvc;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.test.web.servlet.MockMvc;

@SpringBootTest
@AutoConfigureMockMvc
class ConcurrentRoleIsolationTest {
    @Autowired
    private MockMvc mockMvc;

    @Test
    void alternatingRolesDoNotCrossContaminateConcurrentResponses() throws Exception {
        ExecutorService pool = Executors.newFixedThreadPool(8);
        try {
            List<Callable<Boolean>> requests = new ArrayList<>();
            for (int index = 0; index < 80; index++) {
                String role = index % 2 == 0 ? "admin" : "normal";
                String expectedPhone = "admin".equals(role) ? "13800138000" : "***********";
                requests.add(() -> {
                    String body = mockMvc.perform(
                                    get("/test/benchmark/full-cache").header("X-Role", role)
                            )
                            .andReturn()
                            .getResponse()
                            .getContentAsString();
                    return body.contains("\"phone\":\"" + expectedPhone + "\"");
                });
            }
            List<Future<Boolean>> outcomes = pool.invokeAll(requests);
            assertThat(outcomes)
                    .allSatisfy(outcome -> assertThat(outcome.get()).isTrue());
        } finally {
            pool.shutdownNow();
        }
    }
}
