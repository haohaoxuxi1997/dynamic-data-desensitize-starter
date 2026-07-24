package com.desensitize.starter.core;

import com.desensitize.starter.model.DesensitizeRuleDO;
import jakarta.annotation.PostConstruct;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import org.springframework.jdbc.core.BeanPropertyRowMapper;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.stereotype.Component;

@Component
public class DesensitizeRuleCache {
    private volatile Map<String, DesensitizeRuleDO> ruleCache = Map.of();
    private final JdbcTemplate jdbcTemplate;

    public DesensitizeRuleCache(JdbcTemplate jdbcTemplate) {
        this.jdbcTemplate = jdbcTemplate;
    }

    @PostConstruct
    public void init() {
        reload();
    }

    public DesensitizeRuleDO getRule(String fieldName) {
        return ruleCache.get(fieldName);
    }

    public DesensitizeRuleDO queryRule(String fieldName) {
        List<DesensitizeRuleDO> list = jdbcTemplate.query(
                "select * from sys_desensitize_rule where field_name = ? and status = 1",
                new BeanPropertyRowMapper<>(DesensitizeRuleDO.class),
                fieldName
        );
        return list.isEmpty() ? null : list.get(0);
    }

    public synchronized void reload() {
        List<DesensitizeRuleDO> list = jdbcTemplate.query(
                "select * from sys_desensitize_rule where status = 1",
                new BeanPropertyRowMapper<>(DesensitizeRuleDO.class)
        );
        Map<String, DesensitizeRuleDO> replacement = new HashMap<>();
        for (DesensitizeRuleDO rule : list) {
            replacement.put(rule.getFieldName(), rule);
        }
        ruleCache = Map.copyOf(replacement);
    }
}
