package com.desensitize.starter.model;

import lombok.Data;

@Data
public class RoleDesensitizeDO {
    private Long id;
    /** role coding admin/normal/test */
    private String roleCode;
    /** Field ID */
    private String fieldName;
    /** Desensitization levels: 0 (explicit), 1 (semi-desensitization), 2 (full desensitization) */
    private Integer desensitizeLevel;
}