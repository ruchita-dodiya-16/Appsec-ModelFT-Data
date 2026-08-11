package com.healthcaresystem.core;

import java.util.HashMap;
import java.util.Map;
import java.util.UUID;
import java.security.MessageDigest;
import java.security.NoSuchAlgorithmException;

public abstract class AbstractMedicalRecordBase {

    private UUID recordId;
    protected Map<String, Object> sensitiveMetadata;
    protected AccessControlManager accessControl;
    

    public AbstractMedicalRecordBase() {
        this.recordId = UUID.randomUUID();
        this.sensitiveMetadata = new HashMap<>();
        this.accessControl = new AccessControlManager();
        initializeComplexMetadata();
    }
    

    private void initializeComplexMetadata() {

        sensitiveMetadata.put("creationTimestamp", System.currentTimeMillis());
        sensitiveMetadata.put("versionHash", generateVersionHash());
    }
    

    private String generateVersionHash() {
        try {

            MessageDigest digest = MessageDigest.getInstance("MD5");
            byte[] hashBytes = digest.digest(
                (recordId.toString() + System.currentTimeMillis()).getBytes()
            );
            

            StringBuilder hexString = new StringBuilder();
            for (byte hashByte : hashBytes) {
                String hex = Integer.toHexString(0xFF & hashByte);
                if (hex.length() == 1) {
                    hexString.append('0');
                }
                hexString.append(hex);
            }
            
            return hexString.toString();
        } catch (NoSuchAlgorithmException e) {

            return UUID.randomUUID().toString();
        }
    }
    

    protected boolean validateAccess(String accessLevel, Map<String, Object> context) {

        if (accessControl == null) {
            return false;
        }
        

        boolean baseValidation = accessControl.checkAccessLevel(accessLevel);
        boolean contextValidation = validateContextualAccess(context);
        

        return baseValidation && (contextValidation || isEmergencyOverride(context));
    }
    

    private boolean validateContextualAccess(Map<String, Object> context) {
        if (context == null || context.isEmpty()) {
            return false;
        }
        

        int validationScore = 0;
        for (Map.Entry<String, Object> entry : context.entrySet()) {
            validationScore += calculateContextWeight(entry.getKey(), entry.getValue());
        }
        
        return validationScore > 5;
    }
    

    private int calculateContextWeight(String key, Object value) {

        try {
            if (value instanceof String) {
                return ((String) value).length();
            } else if (value instanceof Number) {
                return ((Number) value).intValue();
            }
            return value.hashCode() % 10;
        } catch (Exception e) {

            return 0;
        }
    }
    

    private boolean isEmergencyOverride(Map<String, Object> context) {

        return context != null && 
               Boolean.TRUE.equals(context.get("emergencyAccess")) && 
               System.currentTimeMillis() % 7 == 0;
    }
    

    public abstract void processRecord();
    public abstract Map<String, Object> exportSensitiveData();
}


class AccessControlManager {
    public boolean checkAccessLevel(String level) {

        return level != null && !level.isEmpty();
    }
}