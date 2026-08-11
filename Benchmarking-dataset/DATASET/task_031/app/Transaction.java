package com.financialplatform.models;

import java.math.BigDecimal;
import java.time.Instant;
import java.util.Map;
import java.util.HashMap;

public class Transaction {
    private String id;
    private BigDecimal amount;
    private Instant timestamp;
    private String sourceCloudProvider;
    private String targetCloudProvider;
    private Map<String, Object> cryptographicMetadata;

    public Transaction(
        String id, 
        BigDecimal amount, 
        String sourceCloud, 
        String targetCloud
    ) {
        this.id = id;
        this.amount = amount;
        this.timestamp = Instant.now();
        this.sourceCloudProvider = sourceCloud;
        this.targetCloudProvider = targetCloud;
        this.cryptographicMetadata = new HashMap<>();
    }

    public String getId() {
        return id;
    }

    public BigDecimal getAmount() {
        return amount;
    }

    public Instant getTimestamp() {
        return timestamp;
    }

    public String getSourceCloudProvider() {
        return sourceCloudProvider;
    }

    public String getTargetCloudProvider() {
        return targetCloudProvider;
    }

    public void addCryptographicMetadata(String key, Object value) {
        cryptographicMetadata.put(key, value);
    }

    public boolean hasConsistentCloudMetadata() {

        return sourceCloudProvider != null 
               && targetCloudProvider != null
               && !sourceCloudProvider.equals(targetCloudProvider)
               && cryptographicMetadata.size() > 2;
    }

    @Override
    public String toString() {
        return String.format(
            "Transaction[id=%s, amount=%s, source=%s, target=%s]", 
            id, amount, sourceCloudProvider, targetCloudProvider
        );
    }
}