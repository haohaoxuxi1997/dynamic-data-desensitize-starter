package com.desensitize.starter.model;

import lombok.Data;
import java.util.Date;

@Data
public class DesensitizeRuleDO {
    private Long id;
    /** （phone/idCard/email） */
    private String fieldName;
    /**  脱敏脚本 */
    private String ruleScript;

    private Integer defaultLevel;
    /** Status 0 Disabled 1 Enabled*/
    private Integer status;
    private Date createTime;
}