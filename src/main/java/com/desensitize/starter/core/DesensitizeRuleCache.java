package com.desensitize.starter.core;

import com.desensitize.starter.model.DesensitizeRuleDO;
import org.springframework.jdbc.core.BeanPropertyRowMapper;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.stereotype.Component;

import javax.annotation.PostConstruct;
import javax.annotation.Resource;
import java.util.List;
import java.util.Map;
import java.util.concurrent.ConcurrentHashMap;

@Component
public class DesensitizeRuleCache {

    private final Map<String, DesensitizeRuleDO> ruleCache = new ConcurrentHashMap<>();

    @Resource
    private JdbcTemplate jdbcTemplate;

    // Start initialization
    @PostConstruct
    public void init() {
        reload();
    }

    // External acquisition rules
    public DesensitizeRuleDO getRule(String fieldName) {
        return ruleCache.get(fieldName);
    }

    // [Crucial] Reload all rules from the database.
    public void reload() {
        String sql = "select * from sys_desensitize_rule";
        List<DesensitizeRuleDO> list = jdbcTemplate.query(
                sql,
                new BeanPropertyRowMapper<>(DesensitizeRuleDO.class)
        );
        ruleCache.clear();
        for (DesensitizeRuleDO rule : list) {
            ruleCache.put(rule.getFieldName(), rule);
        }
    }
}