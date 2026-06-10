package com.desensitize.starter.event;

import org.springframework.context.ApplicationEvent;

/** Rule modification events trigger cache refresh */
public class RuleChangeEvent extends ApplicationEvent {
    public RuleChangeEvent(Object source) {
        super(source);
    }
}