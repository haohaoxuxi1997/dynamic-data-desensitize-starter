package com.desensitize.starter;

import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.get;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.jsonPath;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.status;

import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.autoconfigure.web.servlet.AutoConfigureMockMvc;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.test.web.servlet.MockMvc;

@SpringBootTest
@AutoConfigureMockMvc
class BenchmarkEndpointTest {
    @Autowired
    private MockMvc mockMvc;

    @Test
    void fullCacheMasksAllConfiguredFieldsForAnalyst() throws Exception {
        mockMvc.perform(get("/test/benchmark/full-cache").header("X-Role", "analyst"))
                .andExpect(status().isOk())
                .andExpect(jsonPath("$.phone").value("138****8000"))
                .andExpect(jsonPath("$.email").value("t***@163.com"))
                .andExpect(jsonPath("$.idCard").value("***************234"));
    }

    @Test
    void adminReceivesOriginalValues() throws Exception {
        mockMvc.perform(get("/test/benchmark/full-cache").header("X-Role", "admin"))
                .andExpect(status().isOk())
                .andExpect(jsonPath("$.phone").value("13800138000"))
                .andExpect(jsonPath("$.email").value("test_demo@163.com"))
                .andExpect(jsonPath("$.idCard").value("110101199001011234"));
    }

    @Test
    void normalRoleReceivesOpaqueValuesForAllConfiguredFields() throws Exception {
        mockMvc.perform(get("/test/benchmark/full-cache").header("X-Role", "normal"))
                .andExpect(status().isOk())
                .andExpect(jsonPath("$.phone").value("***********"))
                .andExpect(jsonPath("$.email").value("***@***"))
                .andExpect(jsonPath("$.idCard").value("******************"));
    }
}
