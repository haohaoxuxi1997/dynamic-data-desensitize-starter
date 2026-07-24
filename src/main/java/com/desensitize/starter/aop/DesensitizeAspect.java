package com.desensitize.starter.aop;

import com.desensitize.starter.annotation.Desensitize;
import com.desensitize.starter.context.DesensitizeContext;
import com.desensitize.starter.core.DesensitizeRuleCache;
import com.desensitize.starter.core.ExperimentVariant;
import com.desensitize.starter.core.QlExpressExecutor;
import com.desensitize.starter.model.DesensitizeRuleDO;
import com.desensitize.starter.service.RoleDesensitizeService;
import java.lang.reflect.Field;
import lombok.RequiredArgsConstructor;
import org.aspectj.lang.ProceedingJoinPoint;
import org.aspectj.lang.annotation.Around;
import org.aspectj.lang.annotation.Aspect;
import org.springframework.stereotype.Component;

@Aspect
@Component
@RequiredArgsConstructor
public class DesensitizeAspect {
    private final QlExpressExecutor qlExpressExecutor;
    private final DesensitizeRuleCache desensitizeRuleCache;
    private final RoleDesensitizeService roleDesensitizeService;

    @Around("@annotation(desensitize)")
    public Object around(ProceedingJoinPoint pjp, Desensitize desensitize) throws Throwable {
        Object result = pjp.proceed();
        if (result == null) {
            return null;
        }
        String currentRole = DesensitizeContext.getRole();
        ExperimentVariant variant = desensitize.variant();

        for (String fieldName : desensitize.fields()) {
            if (fieldName == null || fieldName.isBlank()) {
                continue;
            }
            Field field = findField(result.getClass(), fieldName);
            field.setAccessible(true);
            Object originalValue = field.get(result);
            Integer level = roleDesensitizeService.getDesensitizeLevel(
                    fieldName,
                    currentRole,
                    variant.usesRoleCache()
            );
            DesensitizeRuleDO rule = variant.usesRuleCache()
                    ? desensitizeRuleCache.getRule(fieldName)
                    : desensitizeRuleCache.queryRule(fieldName);
            if (rule == null || rule.getRuleScript() == null) {
                continue;
            }
            Object desensitizedValue = qlExpressExecutor.execute(
                    rule.getRuleScript(),
                    originalValue,
                    level,
                    variant.usesInstructionCache()
            );
            field.set(result, desensitizedValue);
        }
        return result;
    }

    private Field findField(Class<?> type, String fieldName) throws NoSuchFieldException {
        Class<?> current = type;
        while (current != null) {
            try {
                return current.getDeclaredField(fieldName);
            } catch (NoSuchFieldException ignored) {
                current = current.getSuperclass();
            }
        }
        throw new NoSuchFieldException(type.getName() + "." + fieldName);
    }
}
