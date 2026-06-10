package com.desensitize.starter.core;

import com.ql.util.express.DefaultContext;
import com.ql.util.express.ExpressRunner;
import com.ql.util.express.IExpressContext;
import org.springframework.stereotype.Component;

@Component
public class QlExpressExecutor {
    private final ExpressRunner runner = new ExpressRunner();

    /**
     * Execute the de-identification script
     * @param script
     * @param value
     * @param desensitizeLevel
     * @return
     * @throws Exception
     */
    public Object execute(String script, Object value, Integer desensitizeLevel) throws Exception {
        IExpressContext<String, Object> context = new DefaultContext<>();
        // Injecting built-in variables into a script
        context.put("value", value);
        context.put("level", desensitizeLevel);

        // Execute script: cache instructions, do not print logs
        return runner.execute(script, context, null, true, false);
    }
}