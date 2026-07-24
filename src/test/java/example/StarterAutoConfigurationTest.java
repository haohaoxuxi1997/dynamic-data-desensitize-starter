package example;

import static org.junit.jupiter.api.Assertions.assertNotNull;

import com.desensitize.starter.aop.DesensitizeAspect;
import com.desensitize.starter.context.DesensitizeContextFilter;
import com.desensitize.starter.core.DesensitizeRuleCache;
import com.desensitize.starter.core.QlExpressExecutor;
import com.desensitize.starter.service.RoleDesensitizeService;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.SpringBootConfiguration;
import org.springframework.boot.autoconfigure.EnableAutoConfiguration;
import org.springframework.boot.test.context.SpringBootTest;

@SpringBootTest(
        classes = StarterAutoConfigurationTest.ConsumerApplication.class,
        webEnvironment = SpringBootTest.WebEnvironment.NONE
)
class StarterAutoConfigurationTest {
    @Autowired
    private DesensitizeAspect aspect;

    @Autowired
    private DesensitizeContextFilter filter;

    @Autowired
    private DesensitizeRuleCache ruleCache;

    @Autowired
    private QlExpressExecutor executor;

    @Autowired
    private RoleDesensitizeService roleService;

    @Test
    void starterBeansLoadWithoutComponentScanningTheLibraryPackage() {
        assertNotNull(aspect);
        assertNotNull(filter);
        assertNotNull(ruleCache);
        assertNotNull(executor);
        assertNotNull(roleService);
    }

    @SpringBootConfiguration
    @EnableAutoConfiguration
    static class ConsumerApplication {
    }
}
