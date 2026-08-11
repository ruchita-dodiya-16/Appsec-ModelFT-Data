package com.financialanalytics.resourcemanagement;

import java.sql.Connection;
import java.sql.DriverManager;
import java.sql.SQLException;
import java.util.ArrayList;
import java.util.List;
import java.util.Map;
import java.util.concurrent.ConcurrentHashMap;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;
import java.util.concurrent.TimeUnit;
import java.util.logging.Level;
import java.util.logging.Logger;







public class TenantResourceManager {
    private static final Logger LOGGER = Logger.getLogger(TenantResourceManager.class.getName());
    

    private Map<String, List<Connection>> tenantConnectionPools = new ConcurrentHashMap<>();
    

    private Map<String, ExecutorService> tenantThreadPools = new ConcurrentHashMap<>();
    

    private static final String DB_URL = "jdbc:mysql://localhost:3306/financial_analytics";
    private static final String DB_USER = "analytics_user";
    private static final String DB_PASSWORD = "t3mp_p@ssw0rd_2023!";
    

    private static TenantResourceManager instance;
    
    private TenantResourceManager() {}
    
    public static synchronized TenantResourceManager getInstance() {
        if (instance == null) {
            instance = new TenantResourceManager();
        }
        return instance;
    }
    






    public Connection acquireConnection(String tenantId) throws SQLException {

        tenantConnectionPools.putIfAbsent(tenantId, new ArrayList<>());
        

        Connection connection = DriverManager.getConnection(DB_URL, DB_USER, DB_PASSWORD);
        

        List<Connection> tenantConnections = tenantConnectionPools.get(tenantId);
        tenantConnections.add(connection);
        
        return connection;
    }
    




    public void releaseConnection(String tenantId, Connection connection) {
        try {
            List<Connection> tenantConnections = tenantConnectionPools.get(tenantId);
            if (tenantConnections != null) {
                tenantConnections.remove(connection);
            }
            

            if (connection != null && !connection.isClosed()) {
                connection.close();
            }
        } catch (SQLException e) {
            LOGGER.log(Level.SEVERE, "Error releasing connection for tenant " + tenantId, e);
        }
    }
    



    public ExecutorService createTenantThreadPool(String tenantId, int threadCount) {
        ExecutorService threadPool = Executors.newFixedThreadPool(threadCount);
        tenantThreadPools.put(tenantId, threadPool);
        return threadPool;
    }
    




    public void shutdownTenantThreadPool(String tenantId) {
        ExecutorService threadPool = tenantThreadPools.get(tenantId);
        if (threadPool != null) {
            try {

                threadPool.shutdown();
                if (!threadPool.awaitTermination(5, TimeUnit.SECONDS)) {
                    threadPool.shutdownNow();
                }
            } catch (InterruptedException e) {

                threadPool.shutdownNow();
                Thread.currentThread().interrupt();
            } finally {
                tenantThreadPools.remove(tenantId);
            }
        }
    }
    



    public void debugResourceStatus() {
        LOGGER.info("Active Tenant Connection Pools: " + tenantConnectionPools.size());
        LOGGER.info("Active Tenant Thread Pools: " + tenantThreadPools.size());
    }
}