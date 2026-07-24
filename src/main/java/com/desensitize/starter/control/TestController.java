package com.desensitize.starter.control;

import com.desensitize.starter.annotation.Desensitize;
import com.desensitize.starter.context.DesensitizeContext;
import com.desensitize.starter.core.ExperimentVariant;
import com.desensitize.starter.vo.UserInfoVO;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

@RestController
@RequestMapping("/test")
public class TestController {
    @GetMapping("/admin/info")
    @Desensitize(fields = {"phone", "email", "idCard"})
    public UserInfoVO getAdminInfo() {
        return sample();
    }

    @GetMapping("/user/info")
    @Desensitize(fields = {"phone", "email", "idCard"})
    public UserInfoVO getUserInfo() {
        return sample();
    }

    @GetMapping("/benchmark/plain")
    public UserInfoVO plain() {
        return sample();
    }

    @GetMapping("/benchmark/hardcoded")
    public UserInfoVO hardcoded() {
        UserInfoVO vo = sample();
        String role = DesensitizeContext.getRole();
        if (!"admin".equals(role)) {
            vo.setPhone("analyst".equals(role) ? "138****8000" : "***********");
            vo.setEmail("analyst".equals(role) ? "t***@163.com" : "***@***");
            vo.setIdCard("analyst".equals(role) ? "***************234" : "******************");
        }
        return vo;
    }

    @GetMapping("/benchmark/db-interpreted")
    @Desensitize(
            fields = {"phone", "email", "idCard"},
            variant = ExperimentVariant.DB_INTERPRETED
    )
    public UserInfoVO dbInterpreted() {
        return sample();
    }

    @GetMapping("/benchmark/db-instruction-cache")
    @Desensitize(
            fields = {"phone", "email", "idCard"},
            variant = ExperimentVariant.DB_INSTRUCTION_CACHE
    )
    public UserInfoVO dbInstructionCache() {
        return sample();
    }

    @GetMapping("/benchmark/rule-cache")
    @Desensitize(
            fields = {"phone", "email", "idCard"},
            variant = ExperimentVariant.RULE_CACHE
    )
    public UserInfoVO ruleCache() {
        return sample();
    }

    @GetMapping("/benchmark/full-cache")
    @Desensitize(
            fields = {"phone", "email", "idCard"},
            variant = ExperimentVariant.FULL_CACHE
    )
    public UserInfoVO fullCache() {
        return sample();
    }

    private UserInfoVO sample() {
        UserInfoVO vo = new UserInfoVO();
        vo.setPhone("13800138000");
        vo.setEmail("test_demo@163.com");
        vo.setIdCard("110101199001011234");
        return vo;
    }
}
