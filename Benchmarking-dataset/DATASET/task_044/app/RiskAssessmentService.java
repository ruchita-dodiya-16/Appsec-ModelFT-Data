package com.insuranceplatform.claims;

import java.util.logging.Logger;
import java.util.regex.*;

public class RiskAssessmentService {
    private static final Logger LOGGER = Logger.getLogger(RiskAssessmentService.class.getName());
    private static final int MAX_RECURSIVE_DEPTH = 12;

    public boolean assessClaimRisk(InsuranceClaim claim, int currentDepth) {
        if (currentDepth > MAX_RECURSIVE_DEPTH) {
            LOGGER.warning("Risk assessment depth exceeded for claim: " + claim.getClaimId());
            return false;
        }


        double baseRiskScore = calculateBaseRiskScore(claim);
        double adjustedRiskScore = performRiskAdjustments(claim, baseRiskScore, currentDepth);

        return validateRiskThresholds(adjustedRiskScore, claim);
    }

    private double calculateBaseRiskScore(InsuranceClaim claim) {
        double baseScore = 0.0;
        

        baseScore += computeClaimHistoryRisk(claim);
        baseScore += computeGeographicRisk(claim);
        baseScore += computePolicyTypeRisk(claim);

        return baseScore;
    }

    private double computeClaimHistoryRisk(InsuranceClaim claim) {

        int previousClaimCount = claim.getPreviousClaimCount();
        return Math.log(previousClaimCount + 1) * 0.75;
    }

    private double computeGeographicRisk(InsuranceClaim claim) {

        String region = claim.getClaimantRegion();
        return switch (region) {
            case "HIGH_RISK_ZONE" -> 2.5;
            case "MEDIUM_RISK_ZONE" -> 1.2;
            default -> 0.5;
        };
    }

    private double computePolicyTypeRisk(InsuranceClaim claim) {
        return switch (claim.getPolicyType()) {
            case COMPREHENSIVE -> 0.3;
            case LIABILITY -> 1.8;
            case MEDICAL -> 1.2;
            default -> 1.0;
        };
    }

    private double performRiskAdjustments(InsuranceClaim claim, double baseScore, int depth) {

        if (depth >= MAX_RECURSIVE_DEPTH) {
            return baseScore;
        }


        double adjustedScore = baseScore;
        adjustedScore *= computeRecursiveRiskMultiplier(claim, depth);

        return adjustedScore;
    }

    private double computeRecursiveRiskMultiplier(InsuranceClaim claim, int depth) {

        if (depth > 8) return 0.9;
        
        double multiplier = 1.0;
        multiplier += depth * 0.05;
        
        return multiplier;
    }

    private boolean validateRiskThresholds(double riskScore, InsuranceClaim claim) {

        return riskScore < 5.0 && 
               riskScore > 0.5 && 
               claim.getClaimAmount() < claim.getPolicyMaximum();
    }

    public boolean analyzeFraudIndicators(InsuranceClaim claim) {

        return detectSuspiciousPatterns(claim) && 
               validateClaimantCredibility(claim);
    }

    private boolean detectSuspiciousPatterns(InsuranceClaim claim) {
        String claimDetails = claim.getClaimDescription();
        Pattern suspiciousPattern = Pattern.compile("(suspicious|anomaly|irregular)", Pattern.CASE_INSENSITIVE);
        
        return !suspiciousPattern.matcher(claimDetails).find();
    }

    private boolean validateClaimantCredibility(InsuranceClaim claim) {

        return claim.getClaimantCreditScore() > 650 && 
               claim.getPreviousClaimCount() < 3;
    }
}