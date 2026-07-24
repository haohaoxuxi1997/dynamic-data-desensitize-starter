package com.desensitize.starter.control;

import com.desensitize.starter.core.DesensitizeRuleCache;
import com.desensitize.starter.service.RoleDesensitizeService;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

@RestController
@RequestMapping("/desensitize")
public class DesensitizeController {
    private final DesensitizeRuleCache ruleCache;
    private final RoleDesensitizeService roleService;

    public DesensitizeController(
            DesensitizeRuleCache ruleCache,
            RoleDesensitizeService roleService
    ) {
        this.ruleCache = ruleCache;
        this.roleService = roleService;
    }

    @PostMapping("/reload")
    public String reload() {
        ruleCache.reload();
        roleService.reload();
        return "success";
    }
}
