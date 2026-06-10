package com.desensitize.starter.control;

import com.desensitize.starter.annotation.Desensitize;
import com.desensitize.starter.context.DesensitizeContext;
import com.desensitize.starter.vo.UserInfoVO;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

@RestController
@RequestMapping("/test")
public class TestController {

    /**
     * Administrator Interface: Returns plaintext
     */
    @GetMapping("/admin/info")
    @Desensitize(field = "phone")
    public UserInfoVO getAdminInfo() {
        // 1. Set up the role first
        DesensitizeContext.setRole("admin");
        // 2. Execute business logic
        UserInfoVO vo = new UserInfoVO();
        vo.setPhone("13800138000");
        vo.setEmail("test_demo@163.com");
        vo.setIdCard("110101199001011234");
        return vo;
    }

    /**
     * Regular user interface: Return data masking
     */
    @GetMapping("/user/info")
    @Desensitize(field = "phone")
    public UserInfoVO getUserInfo() {
        DesensitizeContext.setRole("normal");
        UserInfoVO vo = new UserInfoVO();
        vo.setPhone("13800138000");
        vo.setEmail("test_demo@163.com");
        vo.setIdCard("110101199001011234");
        return vo;
    }
}