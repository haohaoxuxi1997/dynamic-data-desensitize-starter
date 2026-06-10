package com.desensitize.starter.context;

public class DesensitizeContext {
    private static final ThreadLocal<String> ROLE_CODE_TL = new ThreadLocal<>();

    /** Set current user role */
    public static void setRole(String roleCode) {
        ROLE_CODE_TL.set(roleCode);
    }

    /** Get current user role */
    public static String getRole() {
        return ROLE_CODE_TL.get();
    }

    /** Clear the context (to prevent memory leaks). */
    public static void clear() {
        ROLE_CODE_TL.remove();
    }
}