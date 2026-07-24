package com.desensitize.starter;

import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.get;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.post;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.jsonPath;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.status;
import static org.junit.jupiter.api.Assertions.assertTrue;

import com.desensitize.starter.service.RoleDesensitizeService;
import java.util.Queue;
import java.util.concurrent.ConcurrentLinkedQueue;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;
import java.util.concurrent.TimeUnit;
import java.util.concurrent.atomic.AtomicBoolean;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.autoconfigure.web.servlet.AutoConfigureMockMvc;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.test.web.servlet.MockMvc;

@SpringBootTest
@AutoConfigureMockMvc
class PolicyReloadIntegrationTest {
    @Autowired
    private MockMvc mockMvc;

    @Autowired
    private JdbcTemplate jdbcTemplate;

    @Autowired
    private RoleDesensitizeService roleService;

    @Test
    void reloadMakesUpdatedRoleMappingVisibleWithoutRestart() throws Exception {
        try {
            jdbcTemplate.update(
                    "update sys_role_desensitize set desensitize_level = 2 "
                            + "where role_code = 'analyst' and field_name = 'phone'"
            );
            mockMvc.perform(post("/desensitize/reload"))
                    .andExpect(status().isOk());
            mockMvc.perform(get("/test/benchmark/full-cache").header("X-Role", "analyst"))
                    .andExpect(status().isOk())
                    .andExpect(jsonPath("$.phone").value("***********"));
        } finally {
            jdbcTemplate.update(
                    "update sys_role_desensitize set desensitize_level = 1 "
                            + "where role_code = 'analyst' and field_name = 'phone'"
            );
            mockMvc.perform(post("/desensitize/reload"))
                    .andExpect(status().isOk());
        }
    }

    @Test
    void readersNeverObserveAnEmptyRoleSnapshotDuringReload() throws Exception {
        AtomicBoolean running = new AtomicBoolean(true);
        Queue<Integer> unexpectedLevels = new ConcurrentLinkedQueue<>();
        ExecutorService readers = Executors.newFixedThreadPool(4);
        try {
            for (int index = 0; index < 4; index++) {
                readers.submit(() -> {
                    while (running.get()) {
                        int level = roleService.getDesensitizeLevel(
                                "phone", "analyst", true
                        );
                        if (level != 0 && level != 1) {
                            unexpectedLevels.add(level);
                        }
                    }
                });
            }
            for (int index = 0; index < 100; index++) {
                jdbcTemplate.update(
                        "update sys_role_desensitize set desensitize_level = ? "
                                + "where role_code = 'analyst' and field_name = 'phone'",
                        index % 2
                );
                roleService.reload();
            }
        } finally {
            running.set(false);
            readers.shutdown();
            assertTrue(readers.awaitTermination(10, TimeUnit.SECONDS));
            jdbcTemplate.update(
                    "update sys_role_desensitize set desensitize_level = 1 "
                            + "where role_code = 'analyst' and field_name = 'phone'"
            );
            roleService.reload();
        }
        assertTrue(
                unexpectedLevels.isEmpty(),
                () -> "Readers observed transient levels: " + unexpectedLevels
        );
    }
}
