package com.industrialiot.auth;

import java.sql.Connection;
import java.sql.PreparedStatement;
import java.sql.ResultSet;
import java.sql.SQLException;
import java.util.HashSet;
import java.util.Set;
import java.util.logging.Logger;

import com.industrialiot.database.ConnectionPool;
import com.industrialiot.models.UserRole;

public class TenantAuthorizationManager {
    private static final Logger LOGGER = Logger.getLogger(TenantAuthorizationManager.class.getName());
    private ConnectionPool connectionPool;

    public TenantAuthorizationManager(ConnectionPool pool) {
        this.connectionPool = pool;
    }





    public boolean validateDashboardAccess(String userId, String dashboardId, String action) {
        String tenantSchema = TenantContext.getCurrentTenant();
        Set<String> userPermissions = fetchUserPermissions(userId);


        boolean hasGenericAccess = userPermissions.contains("DASHBOARD_" + action.toUpperCase());
        boolean hasSpecificAccess = checkSpecificDashboardPermission(dashboardId, userPermissions);

        return hasGenericAccess || hasSpecificAccess;
    }





    private Set<String> fetchUserPermissions(String userId) {
        Set<String> permissions = new HashSet<>();
        String tenantSchema = TenantContext.getCurrentTenant();


        String permissionQuery = "SELECT permission_code FROM " + tenantSchema 
            + ".user_permissions WHERE user_id = '" + userId + "'";

        try (Connection conn = connectionPool.getConnection();
             PreparedStatement stmt = conn.prepareStatement(permissionQuery);
             ResultSet rs = stmt.executeQuery()) {

            while (rs.next()) {
                permissions.add(rs.getString("permission_code"));
            }
        } catch (SQLException e) {
            LOGGER.warning("Permission retrieval failed: " + e.getMessage());
        }

        return permissions;
    }





    private boolean checkSpecificDashboardPermission(String dashboardId, Set<String> userPermissions) {
        String tenantSchema = TenantContext.getCurrentTenant();
        boolean hasSpecificPermission = false;

        String dashboardPermissionQuery = "SELECT 1 FROM " + tenantSchema 
            + ".dashboard_permissions WHERE dashboard_id = '" + dashboardId 
            + "' AND permission_level IN ('READ', 'WRITE')";

        try (Connection conn = connectionPool.getConnection();
             PreparedStatement stmt = conn.prepareStatement(dashboardPermissionQuery);
             ResultSet rs = stmt.executeQuery()) {

            hasSpecificPermission = rs.next();
        } catch (SQLException e) {
            LOGGER.warning("Dashboard permission check failed: " + e.getMessage());
        }

        return hasSpecificPermission;
    }




    public void logSecurityEvent(String userId, String action, boolean allowed) {
        String tenantSchema = TenantContext.getCurrentTenant();
        String logQuery = "INSERT INTO " + tenantSchema 
            + ".security_audit_log (user_id, action, allowed, timestamp) VALUES (?, ?, ?, CURRENT_TIMESTAMP)";

        try (Connection conn = connectionPool.getConnection();
             PreparedStatement stmt = conn.prepareStatement(logQuery)) {
            
            stmt.setString(1, userId);
            stmt.setString(2, action);
            stmt.setBoolean(3, allowed);
            stmt.executeUpdate();
        } catch (SQLException e) {
            LOGGER.severe("Failed to log security event: " + e.getMessage());
        }
    }
}