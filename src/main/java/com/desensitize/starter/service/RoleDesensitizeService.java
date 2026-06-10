package com.desensitize.starter.service;

import com.desensitize.starter.model.DesensitizeRuleDO;
import com.desensitize.starter.model.RoleDesensitizeDO;
import com.desensitize.starter.core.DesensitizeRuleCache;
import org.springframework.jdbc.core.BeanPropertyRowMapper;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.stereotype.Service;
import org.springframework.util.CollectionUtils;

import javax.annotation.Resource;
import java.util.List;

@Service
public class RoleDesensitizeService {

    @Resource
    private JdbcTemplate jdbcTemplate;

    @Resource
    private DesensitizeRuleCache ruleCache;

    /**
     * To call an aspect: pass in the role and the field to get the anonymization level.
     */
    public Integer getDesensitizeLevel(String fieldName, String roleCode) {
//        // 1. First check the caching rules; if no rules are found, return 0 directly (no data masking).
//        DesensitizeRuleDO rule = ruleCache.getRule(fieldName);
//        if (rule == null) {
//            return 0;
//        }
//
//        // 2. If the role is empty, use the default level field.
//        if (roleCode == null || roleCode.trim().isEmpty()) {
//            return rule.getDefaultLevel();
//        }
//
//        // 3. Querying role configuration securely will not throw zero exceptions.
//        String sql = "select desensitize_level from sys_role_desensitize where role_code = ? and field_name = ? limit 1";
//        List<RoleDesensitizeDO> list = jdbcTemplate.query(
//                sql,
//                new Object[]{roleCode, fieldName},
//                new BeanPropertyRowMapper<>(RoleDesensitizeDO.class)
//        );
//
//        // 4. If configured, the system returns the configured level; otherwise, it returns the default level.
//        if (!CollectionUtils.isEmpty(list)) {
//            return list.get(0).getDesensitizeLevel();
//        } else {
//            return rule.getDefaultLevel();
//        }
        // 1. [Control group experiment modification] Disable local caching and force a lookup of the database rule table.
        String ruleSql = "select * from sys_desensitize_rule where field_name = ? limit 1";
        List<DesensitizeRuleDO> ruleList = jdbcTemplate.query(
                ruleSql,
                new Object[]{fieldName},
                new BeanPropertyRowMapper<>(DesensitizeRuleDO.class)
        );

        if (org.springframework.util.CollectionUtils.isEmpty(ruleList)) {
            return 0;
        }
        DesensitizeRuleDO rule = ruleList.get(0);
        return rule.getDefaultLevel();

    }

    /**
     * Compatible with other calling scenarios: Pass only field names
     */
    public Integer getDesensitizeLevel(String fieldName) {
        return getDesensitizeLevel(fieldName, null);
    }
}