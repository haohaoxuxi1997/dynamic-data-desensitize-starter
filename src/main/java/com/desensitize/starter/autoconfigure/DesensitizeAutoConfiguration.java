package com.desensitize.starter.autoconfigure;

import com.desensitize.starter.aop.DesensitizeAspect;
import com.desensitize.starter.context.DesensitizeContextFilter;
import com.desensitize.starter.core.DesensitizeRuleCache;
import com.desensitize.starter.core.QlExpressExecutor;
import com.desensitize.starter.service.RoleDesensitizeService;
import org.springframework.boot.autoconfigure.AutoConfiguration;
import org.springframework.context.annotation.Import;

@AutoConfiguration
@Import({
        DesensitizeAspect.class,
        DesensitizeContextFilter.class,
        DesensitizeRuleCache.class,
        QlExpressExecutor.class,
        RoleDesensitizeService.class
})
public class DesensitizeAutoConfiguration {
}
