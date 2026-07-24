package com.desensitize.starter.service;

import com.desensitize.starter.core.DesensitizeRuleCache;
import com.desensitize.starter.model.RoleDesensitizeDO;
import jakarta.annotation.PostConstruct;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import org.springframework.jdbc.core.BeanPropertyRowMapper;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.stereotype.Service;

@Service
public class RoleDesensitizeService {
    private final JdbcTemplate jdbcTemplate;
    private final DesensitizeRuleCache ruleCache;
    private volatile Map<String, Integer> roleLevelCache = Map.of();

    public RoleDesensitizeService(JdbcTemplate jdbcTemplate, DesensitizeRuleCache ruleCache) {
        this.jdbcTemplate = jdbcTemplate;
        this.ruleCache = ruleCache;
    }

    @PostConstruct
    public void init() {
        reload();
    }

    public Integer getDesensitizeLevel(String fieldName, String roleCode, boolean useCache) {
        if (useCache) {
            Integer configured = roleLevelCache.get(key(roleCode, fieldName));
            return configured == null ? defaultLevel(fieldName) : configured;
        }
        List<RoleDesensitizeDO> list = jdbcTemplate.query(
                "select * from sys_role_desensitize where role_code = ? and field_name = ?",
                new BeanPropertyRowMapper<>(RoleDesensitizeDO.class),
                roleCode,
                fieldName
        );
        return list.isEmpty() ? defaultLevel(fieldName) : list.get(0).getDesensitizeLevel();
    }

    public synchronized void reload() {
        List<RoleDesensitizeDO> list = jdbcTemplate.query(
                "select * from sys_role_desensitize",
                new BeanPropertyRowMapper<>(RoleDesensitizeDO.class)
        );
        Map<String, Integer> replacement = new HashMap<>();
        for (RoleDesensitizeDO entry : list) {
            replacement.put(
                    key(entry.getRoleCode(), entry.getFieldName()),
                    entry.getDesensitizeLevel()
            );
        }
        roleLevelCache = Map.copyOf(replacement);
    }

    private int defaultLevel(String fieldName) {
        var rule = ruleCache.getRule(fieldName);
        return rule == null || rule.getDefaultLevel() == null ? 2 : rule.getDefaultLevel();
    }

    private String key(String roleCode, String fieldName) {
        return String.valueOf(roleCode) + '\u0000' + fieldName;
    }
}
