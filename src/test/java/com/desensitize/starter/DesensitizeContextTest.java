package com.desensitize.starter;

import static org.assertj.core.api.Assertions.assertThat;

import com.desensitize.starter.context.DesensitizeContext;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;
import java.util.concurrent.Future;
import org.junit.jupiter.api.Test;

class DesensitizeContextTest {
    @Test
    void scopeClearsThreadLocalAfterEachRequest() throws Exception {
        ExecutorService pool = Executors.newSingleThreadExecutor();
        try {
            Future<Boolean> first = pool.submit(() -> {
                try (DesensitizeContext.Scope ignored = DesensitizeContext.open("admin")) {
                    return "admin".equals(DesensitizeContext.getRole());
                }
            });
            Future<Boolean> second = pool.submit(DesensitizeContext::isEmpty);
            assertThat(first.get()).isTrue();
            assertThat(second.get()).isTrue();
        } finally {
            pool.shutdownNow();
        }
    }
}

