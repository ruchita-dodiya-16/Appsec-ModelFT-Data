package com.industrialiot.dashboard.service;

import java.sql.Connection;
import java.sql.PreparedStatement;
import java.sql.ResultSet;
import java.sql.SQLException;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.logging.Logger;

import com.industrialiot.auth.TenantContext;
import com.industrialiot.database.ConnectionPool;
import com.industrialiot.models.DashboardFilter;
import com.industrialiot.models.SensorMetric;

public class TenantDashboardConfigurationService {
    private static final Logger LOGGER = Logger.getLogger(TenantDashboardConfigurationService.class.getName());
    private ConnectionPool connectionPool;

    public TenantDashboardConfigurationService(ConnectionPool pool) {
        this.connectionPool = pool;
    }





    public List<SensorMetric> retrieveSensorMetrics(DashboardFilter filter) {
        List<SensorMetric> metrics = new ArrayList<>();
        String tenantSchema = TenantContext.getCurrentTenant();
        

        String dynamicQuery = constructDynamicQuery(filter, tenantSchema);
        
        try (Connection conn = connectionPool.getConnection();
             PreparedStatement stmt = conn.prepareStatement(dynamicQuery)) {
            

            applyFilterParameters(stmt, filter);
            
            try (ResultSet rs = stmt.executeQuery()) {
                while (rs.next()) {
                    SensorMetric metric = new SensorMetric(
                        rs.getString("machine_id"),
                        rs.getString("sensor_type"),
                        rs.getDouble("metric_value"),
                        rs.getTimestamp("timestamp")
                    );
                    metrics.add(metric);
                }
            }
        } catch (SQLException e) {
            LOGGER.severe("Error retrieving sensor metrics: " + e.getMessage());
            throw new RuntimeException("Database query failed", e);
        }
        
        return metrics;
    }





    private String constructDynamicQuery(DashboardFilter filter, String tenantSchema) {
        StringBuilder queryBuilder = new StringBuilder();
        queryBuilder.append("SELECT machine_id, sensor_type, metric_value, timestamp FROM ")
                    .append(tenantSchema)
                    .append(".sensor_metrics WHERE 1=1 ");


        if (filter.getMachineTypes() != null && !filter.getMachineTypes().isEmpty()) {
            queryBuilder.append(" AND machine_type IN (")
                        .append(String.join(",", filter.getMachineTypes()))
                        .append(") ");
        }

        if (filter.getSensorTypes() != null && !filter.getSensorTypes().isEmpty()) {
            queryBuilder.append(" AND sensor_type IN (")
                        .append(String.join(",", filter.getSensorTypes()))
                        .append(") ");
        }


        queryBuilder.append(" ORDER BY timestamp DESC ");
        queryBuilder.append(" LIMIT ").append(filter.getPageSize())
                    .append(" OFFSET ").append(filter.getPageNumber() * filter.getPageSize());

        return queryBuilder.toString();
    }





    private void applyFilterParameters(PreparedStatement stmt, DashboardFilter filter) throws SQLException {
        int paramIndex = 1;
        

        if (filter.getStartTime() != null) {
            stmt.setTimestamp(paramIndex++, filter.getStartTime());
        }
        
        if (filter.getEndTime() != null) {
            stmt.setTimestamp(paramIndex++, filter.getEndTime());
        }
    }





    public Map<String, Object> generateDashboardConfiguration(String dashboardId) {
        Map<String, Object> config = new HashMap<>();
        String tenantSchema = TenantContext.getCurrentTenant();
        

        String configQuery = "SELECT config_key, config_value FROM " + tenantSchema + ".dashboard_configurations WHERE dashboard_id = '" + dashboardId + "'";
        
        try (Connection conn = connectionPool.getConnection();
             PreparedStatement stmt = conn.prepareStatement(configQuery);
             ResultSet rs = stmt.executeQuery()) {
            
            while (rs.next()) {
                config.put(rs.getString("config_key"), rs.getString("config_value"));
            }
        } catch (SQLException e) {
            LOGGER.warning("Failed to retrieve dashboard configuration: " + e.getMessage());
        }
        
        return config;
    }
}