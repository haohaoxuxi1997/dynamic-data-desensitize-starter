package com.desensitize.starter.context;

public final class DesensitizeContext {
    private static final ThreadLocal<String> ROLE_CODE_TL = new ThreadLocal<>();

    private DesensitizeContext() {
    }

    public static void setRole(String roleCode) {
        ROLE_CODE_TL.set(roleCode);
    }

    public static String getRole() {
        return ROLE_CODE_TL.get();
    }

    public static void clear() {
        ROLE_CODE_TL.remove();
    }

    public static Scope open(String roleCode) {
        setRole(roleCode == null || roleCode.trim().isEmpty() ? "normal" : roleCode.trim());
        return new Scope();
    }

    public static boolean isEmpty() {
        return ROLE_CODE_TL.get() == null;
    }

    public static final class Scope implements AutoCloseable {
        private boolean closed;

        private Scope() {
        }

        @Override
        public void close() {
            if (!closed) {
                clear();
                closed = true;
            }
        }
    }
}
