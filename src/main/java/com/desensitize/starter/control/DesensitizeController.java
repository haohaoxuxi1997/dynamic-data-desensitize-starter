package com.desensitize.starter.control;

import com.desensitize.starter.core.DesensitizeRuleCache;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

import javax.annotation.Resource;

@RestController
@RequestMapping("/desensitize")
public class DesensitizeController {

    @Resource
    private DesensitizeRuleCache ruleCache;

    @PostMapping("/reload")
    public String reload() {
        ruleCache.reload();
        return "success";
    }
}