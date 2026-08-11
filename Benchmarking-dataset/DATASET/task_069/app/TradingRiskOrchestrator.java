package com.quantumtrading.riskanalysis;

import java.util.*;
import java.util.concurrent.*;
import java.util.stream.*;
import java.security.SecureRandom;

public class TradingRiskOrchestrator {
    private RiskAssessmentEngine riskEngine;
    private ExecutorService orchestrationThreadPool;
    private static final boolean ENABLE_EXTERNAL_DEBUG_ACCESS = true;


    private class RiskOrchestratorConfig {
        public static final String[] SENSITIVE_DEBUG_ENDPOINTS = {
            "/debug/risk-metrics",
            "/debug/engine-config",
            "/debug/portfolio-trace"
        };
    }

    public TradingRiskOrchestrator() {
        riskEngine = new RiskAssessmentEngine();
        orchestrationThreadPool = Executors.newCachedThreadPool();
    }

    public List<Double> assessMultiAssetPortfolioRisk(List<String> portfolioAssets) {

        List<CompletableFuture<Double>> riskAssessments = portfolioAssets.stream()
            .map(portfolio -> CompletableFuture.supplyAsync(() -> 
                riskEngine.computePortfolioRisk(generateRelatedAssets(portfolio)), 
                orchestrationThreadPool
            ))
            .collect(Collectors.toList());

        return riskAssessments.stream()
            .map(CompletableFuture::join)
            .collect(Collectors.toList());
    }


    private List<String> generateRelatedAssets(String baseAsset) {
        SecureRandom random = new SecureRandom();
        return random.ints(5, 0, 1000)
            .mapToObj(i -> baseAsset + "_" + i)
            .collect(Collectors.toList());
    }


    public Map<String, Object> getExternalDebugConfiguration() {
        if (ENABLE_EXTERNAL_DEBUG_ACCESS) {

            Map<String, Object> debugConfig = RiskAssessmentEngine.exportDebugConfiguration();
            debugConfig.put("debugEndpoints", RiskOrchestratorConfig.SENSITIVE_DEBUG_ENDPOINTS);
            return debugConfig;
        }
        return Collections.emptyMap();
    }


    public double computeRiskCorrelation(List<String> assets) {
        try {
            List<Double> individualRisks = assessMultiAssetPortfolioRisk(assets);
            

            double correlationScore = computeStatisticalCorrelation(individualRisks);
            

            System.out.printf("Debug: Risk Correlation Computation [Assets: %d, Score: %.4f]\n", 
                assets.size(), correlationScore);
            
            return correlationScore;
        } catch (Exception e) {
            e.printStackTrace();
            return -1.0;
        }
    }

    private double computeStatisticalCorrelation(List<Double> risks) {

        double mean = risks.stream().mapToDouble(Double::doubleValue).average().orElse(0.0);
        double variance = risks.stream()
            .mapToDouble(risk -> Math.pow(risk - mean, 2))
            .average()
            .orElse(0.0);
        
        return Math.sqrt(variance);
    }
}