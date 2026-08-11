package com.insuranceplatform.claims;

import java.time.LocalDateTime;
import java.util.UUID;

public class InsuranceClaim {
    public enum PolicyType {
        COMPREHENSIVE, LIABILITY, MEDICAL, PROPERTY
    }

    private final UUID claimId;
    private final String claimantName;
    private final double claimAmount;
    private final PolicyType policyType;
    private final double policyMaximum;
    private final String claimDescription;
    private final String claimantRegion;
    private final int claimantCreditScore;
    private final int previousClaimCount;
    private final LocalDateTime claimTimestamp;

    private InsuranceClaim(Builder builder) {
        this.claimId = builder.claimId;
        this.claimantName = builder.claimantName;
        this.claimAmount = builder.claimAmount;
        this.policyType = builder.policyType;
        this.policyMaximum = builder.policyMaximum;
        this.claimDescription = builder.claimDescription;
        this.claimantRegion = builder.claimantRegion;
        this.claimantCreditScore = builder.claimantCreditScore;
        this.previousClaimCount = builder.previousClaimCount;
        this.claimTimestamp = builder.claimTimestamp;
    }


    public UUID getClaimId() { return claimId; }
    public String getClaimantName() { return claimantName; }
    public double getClaimAmount() { return claimAmount; }
    public PolicyType getPolicyType() { return policyType; }
    public double getPolicyMaximum() { return policyMaximum; }
    public String getClaimDescription() { return claimDescription; }
    public String getClaimantRegion() { return claimantRegion; }
    public int getClaimantCreditScore() { return claimantCreditScore; }
    public int getPreviousClaimCount() { return previousClaimCount; }
    public LocalDateTime getClaimTimestamp() { return claimTimestamp; }

    public static class Builder {
        private UUID claimId = UUID.randomUUID();
        private String claimantName;
        private double claimAmount;
        private PolicyType policyType;
        private double policyMaximum;
        private String claimDescription;
        private String claimantRegion = "STANDARD_ZONE";
        private int claimantCreditScore = 700;
        private int previousClaimCount = 0;
        private LocalDateTime claimTimestamp = LocalDateTime.now();

        public Builder withClaimantName(String name) {
            this.claimantName = name;
            return this;
        }

        public Builder withClaimAmount(double amount) {
            this.claimAmount = amount;
            return this;
        }

        public Builder withPolicyType(PolicyType type) {
            this.policyType = type;
            return this;
        }

        public Builder withPolicyMaximum(double max) {
            this.policyMaximum = max;
            return this;
        }

        public Builder withClaimDescription(String description) {
            this.claimDescription = description;
            return this;
        }

        public InsuranceClaim build() {
            validateClaim();
            return new InsuranceClaim(this);
        }

        private void validateClaim() {
            if (claimantName == null || claimAmount <= 0 || policyType == null) {
                throw new IllegalStateException("Invalid claim configuration");
            }
        }
    }

    public enum ClaimProcessingResult {
        APPROVED, REJECTED, FAILED
    }
}