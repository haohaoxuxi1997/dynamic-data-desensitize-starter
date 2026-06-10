package com.desensitize.starter.context;

/**
 * User role context holder
 * Implement intra-thread data sharing by storing the user role of the current request using ThreadLocal.
 */
public class UserContextHolder {

    // ThreadLocal Thread variable, storing the current user role
    private static final ThreadLocal<String> ROLE_HOLDER = new ThreadLocal<>();

    /**
     * Set current user role
     * @param role User role ID（admin/user）
     */
    public static void setRole(String role) {
        ROLE_HOLDER.set(role);
    }

    /**
     * Get current user role
     * @return current role
     */
    public static String getRole() {
        return ROLE_HOLDER.get();
    }

    /**
     * Clear role information (must be called after the request is completed to avoid memory leaks).
     */
    public static void clear() {
        ROLE_HOLDER.remove();
    }
}