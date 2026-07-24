package com.desensitize.starter.core;

import com.ql.util.express.DefaultContext;
import com.ql.util.express.ExpressRunner;
import com.ql.util.express.IExpressContext;
import org.springframework.stereotype.Component;

@Component
public class QlExpressExecutor {
    private final ExpressRunner runner = new ExpressRunner();

    public Object execute(
            String script,
            Object value,
            Integer desensitizeLevel,
            boolean cacheInstruction
    ) throws Exception {
        IExpressContext<String, Object> context = new DefaultContext<>();
        context.put("value", value);
        context.put("level", desensitizeLevel);
        return runner.execute(script, context, null, cacheInstruction, false);
    }
}
