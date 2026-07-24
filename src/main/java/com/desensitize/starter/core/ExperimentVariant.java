package com.desensitize.starter.core;

public enum ExperimentVariant {
    DB_INTERPRETED(false, false, false),
    DB_INSTRUCTION_CACHE(false, false, true),
    RULE_CACHE(true, false, true),
    FULL_CACHE(true, true, true);

    private final boolean ruleCache;
    private final boolean roleCache;
    private final boolean instructionCache;

    ExperimentVariant(boolean ruleCache, boolean roleCache, boolean instructionCache) {
        this.ruleCache = ruleCache;
        this.roleCache = roleCache;
        this.instructionCache = instructionCache;
    }

    public boolean usesRuleCache() {
        return ruleCache;
    }

    public boolean usesRoleCache() {
        return roleCache;
    }

    public boolean usesInstructionCache() {
        return instructionCache;
    }
}

