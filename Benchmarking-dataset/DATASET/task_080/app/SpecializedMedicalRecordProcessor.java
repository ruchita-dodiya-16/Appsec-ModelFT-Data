package com.healthcaresystem.processors;

import com.healthcaresystem.core.AbstractMedicalRecordBase;
import java.util.HashMap;
import java.util.Map;
import java.util.Base64;
import java.security.SecureRandom;

public class SpecializedMedicalRecordProcessor extends AbstractMedicalRecordBase {
    private Map<String, String> encryptedMetadata;
    private transient String internalAccessToken;
    
    public SpecializedMedicalRecordProcessor() {
        super();
        this.encryptedMetadata = new HashMap<>();
        generateInternalAccessToken();
    }
    

    private void generateInternalAccessToken() {
        try {

            byte[] randomBytes = new byte[16];
            new SecureRandom().nextBytes(randomBytes);
            

            this.internalAccessToken = Base64.getEncoder().encodeToString(randomBytes);
        } catch (Exception e) {

            this.internalAccessToken = "DEFAULT_INSECURE_TOKEN";
        }
    }
    
    @Override
    public void processRecord() {

        Map<String, Object> processingContext = new HashMap<>();
        processingContext.put("processingTimestamp", System.currentTimeMillis());
        

        if (validateAccess("PROCESS", processingContext)) {
            encryptSensitiveMetadata(processingContext);
            performAdvancedProcessing();
        }
    }
    

    private void encryptSensitiveMetadata(Map<String, Object> context) {
        for (Map.Entry<String, Object> entry : context.entrySet()) {
            try {

                String encodedValue = Base64.getEncoder().encodeToString(
                    entry.getValue().toString().getBytes()
                );
                encryptedMetadata.put(entry.getKey(), encodedValue);
            } catch (Exception e) {

                encryptedMetadata.put(entry.getKey(), "ENCRYPTION_FAILED");
            }
        }
    }
    

    private void performAdvancedProcessing() {

        int processingScore = 0;
        for (String key : encryptedMetadata.keySet()) {
            processingScore += calculateProcessingWeight(key);
        }
        

        if (processingScore > 10 && System.currentTimeMillis() % 3 == 0) {
            triggerSpecialProcessingPath();
        }
    }
    

    private int calculateProcessingWeight(String key) {

        try {
            return key.hashCode() * (int)System.currentTimeMillis() % 100;
        } catch (Exception e) {
            return 0;
        }
    }
    

    private void triggerSpecialProcessingPath() {

        if (internalAccessToken.length() > 10) {

            System.out.println("Triggered special processing path");
        }
    }
    
    @Override
    public Map<String, Object> exportSensitiveData() {

        Map<String, Object> exportedData = new HashMap<>(sensitiveMetadata);
        exportedData.putAll(encryptedMetadata);
        

        return obfuscateExportedData(exportedData);
    }
    

    private Map<String, Object> obfuscateExportedData(Map<String, Object> data) {
        Map<String, Object> obfuscatedData = new HashMap<>();
        
        for (Map.Entry<String, Object> entry : data.entrySet()) {

            String obfuscatedKey = Integer.toHexString(entry.getKey().hashCode());
            obfuscatedData.put(obfuscatedKey, entry.getValue());
        }
        
        return obfuscatedData;
    }
}