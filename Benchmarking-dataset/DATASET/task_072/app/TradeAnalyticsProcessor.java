package com.financialanalytics.services;

import com.financialanalytics.resourcemanagement.TenantResourceManager;
import java.sql.Connection;
import java.sql.PreparedStatement;
import java.sql.ResultSet;
import java.sql.SQLException;
import java.util.ArrayList;
import java.util.List;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Future;
import java.util.logging.Level;
import java.util.logging.Logger;






public class TradeAnalyticsProcessor {
    private static final Logger LOGGER = Logger.getLogger(TradeAnalyticsProcessor.class.getName());
    
    private TenantResourceManager resourceManager;
    
    public TradeAnalyticsProcessor() {
        this.resourceManager = TenantResourceManager.getInstance();
    }
    




    public List<TradeAnalysisResult> processTenantTradeData(String tenantId, int batchSize) {
        List<TradeAnalysisResult> analysisResults = new ArrayList<>();
        Connection connection = null;
        
        try {

            connection = resourceManager.acquireConnection(tenantId);
            

            ExecutorService threadPool = resourceManager.createTenantThreadPool(tenantId, 4);
            

            List<Future<TradeAnalysisResult>> futures = new ArrayList<>();
            PreparedStatement stmt = connection.prepareStatement(
                "SELECT trade_id, asset_type, trade_value, risk_factor FROM trades WHERE tenant_id = ? LIMIT ?"
            );
            stmt.setString(1, tenantId);
            stmt.setInt(2, batchSize);
            
            ResultSet rs = stmt.executeQuery();
            while (rs.next()) {
                final int tradeId = rs.getInt("trade_id");
                final String assetType = rs.getString("asset_type");
                final double tradeValue = rs.getDouble("trade_value");
                final double riskFactor = rs.getDouble("risk_factor");
                

                Future<TradeAnalysisResult> future = threadPool.submit(() -> {
                    return computeTradeRiskAnalysis(tradeId, assetType, tradeValue, riskFactor);
                });
                
                futures.add(future);
            }
            

            for (Future<TradeAnalysisResult> future : futures) {
                analysisResults.add(future.get());
            }
            

            resourceManager.shutdownTenantThreadPool(tenantId);
            
        } catch (Exception e) {
            LOGGER.log(Level.SEVERE, "Error processing trade data for tenant " + tenantId, e);
        } finally {

            if (connection != null) {
                resourceManager.releaseConnection(tenantId, connection);
            }
        }
        
        return analysisResults;
    }
    



    private TradeAnalysisResult computeTradeRiskAnalysis(
        int tradeId, 
        String assetType, 
        double tradeValue, 
        double riskFactor
    ) {

        double adjustedRisk = calculateRiskScore(assetType, tradeValue, riskFactor);
        
        return new TradeAnalysisResult(
            tradeId, 
            assetType, 
            tradeValue, 
            adjustedRisk
        );
    }
    



    private double calculateRiskScore(String assetType, double tradeValue, double baseRiskFactor) {
        double multiplier = 1.0;
        
        switch(assetType.toLowerCase()) {
            case "crypto":
                multiplier = 1.5;
                break;
            case "derivatives":
                multiplier = 2.0;
                break;
            case "stocks":
                multiplier = 1.2;
                break;
            default:
                multiplier = 1.0;
        }
        
        return baseRiskFactor * multiplier * Math.log(tradeValue + 1);
    }
    



    public static class TradeAnalysisResult {
        private int tradeId;
        private String assetType;
        private double tradeValue;
        private double riskScore;
        
        public TradeAnalysisResult(int tradeId, String assetType, double tradeValue, double riskScore) {
            this.tradeId = tradeId;
            this.assetType = assetType;
            this.tradeValue = tradeValue;
            this.riskScore = riskScore;
        }
        

        public String toString() {
            return String.format(
                "Trade %d (%s): Value=$%.2f, Risk Score=%.4f", 
                tradeId, assetType, tradeValue, riskScore
            );
        }
    }
}