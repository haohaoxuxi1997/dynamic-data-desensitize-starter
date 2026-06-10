package com.desensitize.starter.aop;

import com.desensitize.starter.annotation.Desensitize;
import com.desensitize.starter.context.DesensitizeContext;
import com.desensitize.starter.core.DesensitizeRuleCache;
import com.desensitize.starter.core.QlExpressExecutor;
import com.desensitize.starter.model.DesensitizeRuleDO;
import com.desensitize.starter.service.RoleDesensitizeService;
import lombok.RequiredArgsConstructor;
import org.aspectj.lang.ProceedingJoinPoint;
import org.aspectj.lang.annotation.Around;
import org.aspectj.lang.annotation.Aspect;
import org.springframework.stereotype.Component;

import java.lang.reflect.Field;

@Aspect
@Component
@RequiredArgsConstructor
public class DesensitizeAspect {

    private final QlExpressExecutor qlExpressExecutor;
    private final DesensitizeRuleCache desensitizeRuleCache;
    private final RoleDesensitizeService roleDesensitizeService;

    @Around("@annotation(desensitize)")
    public Object around(ProceedingJoinPoint pjp, Desensitize desensitize) throws Throwable {

        // 2. Execute the original business method and get the return value.
        Object result = pjp.proceed();

        // 1. First, store the current character in a temporary variable to prevent it from being cleared prematurely by the Controller.
        String currentRole = DesensitizeContext.getRole();

        // 3. Get field names from annotations
        String fieldName = desensitize.field();
        if (fieldName == null || fieldName.isEmpty()) {
            return result;
        }

        // 4. Retrieve the target field and enable reflection access.
        Field field = result.getClass().getDeclaredField(fieldName);
        field.setAccessible(true);

        // 5. Get the original value of the field
        Object originalValue = field.get(result);

        // 6. Call the 2-parameter method, pass in the temporary role, and get the desensitization level.
        Integer desensitizeLevel = roleDesensitizeService.getDesensitizeLevel(fieldName, currentRole);

        // 7. Get the de-identification rule script
        DesensitizeRuleDO rule = desensitizeRuleCache.getRule(fieldName);
        if (rule == null || rule.getRuleScript() == null) {
            return result;
        }
        String script = rule.getRuleScript();

        // 8. Perform desensitization
        Object desensitizedValue = qlExpressExecutor.execute(script, originalValue, desensitizeLevel);

        // 9. Put the desensitized value back into VO
        field.set(result, desensitizedValue);

        // 10. return final result
        return result;
    }
}