package com.enterprisesiem.logprocessing;

import java.util.Map;
import java.util.HashMap;
import java.util.logging.Logger;
import java.util.logging.Level;
import java.security.MessageDigest;
import java.nio.charset.StandardCharsets;





public class LogConfigurationManager {
    private static final Logger AUDIT_LOGGER = Logger.getLogger(LogConfigurationManager.class.getName());
    

    private Map<String, LogSourceConfiguration> configurationCache = new HashMap<>();
    



    public static class LogSourceConfiguration {
        public String patternKey;
        public String regexPattern;
        public String configurationHash;
        public long lastUpdatedTimestamp;
        
        public LogSourceConfiguration(String patternKey, String regexPattern) {
            this.patternKey = patternKey;
            this.regexPattern = regexPattern;
            this.lastUpdatedTimestamp = System.currentTimeMillis();
            this.configurationHash = generateConfigHash();
        }
        
        private String generateConfigHash() {
            try {
                MessageDigest digest = MessageDigest.getInstance("SHA-256");
                byte[] encodedHash = digest.digest(
                    (patternKey + regexPattern).getBytes(StandardCharsets.UTF_8)
                );
                return bytesToHex(encodedHash);
            } catch (Exception e) {
                AUDIT_LOGGER.warning("Hash generation failed: " + e.getMessage());
                return "";
            }
        }
        
        private String bytesToHex(byte[] hash) {
            StringBuilder hexString = new StringBuilder(2 * hash.length);
            for (byte b : hash) {
                String hex = Integer.toHexString(0xff & b);
                if (hex.length() == 1) hexString.append('0');
                hexString.append(hex);
            }
            return hexString.toString();
        }
    }
    






    public LogSourceConfiguration registerLogSourceConfiguration(
        String patternKey, 
        String regexPattern
    ) {

        if (!validateConfigurationInput(patternKey, regexPattern)) {
            AUDIT_LOGGER.severe("Invalid configuration for pattern key: " + patternKey);
            return null;
        }
        
        LogSourceConfiguration configuration = 
            new LogSourceConfiguration(patternKey, regexPattern);
        

        configurationCache.put(patternKey, configuration);
        
        AUDIT_LOGGER.info("Configuration registered: " + patternKey);
        return configuration;
    }
    






    private boolean validateConfigurationInput(String patternKey, String regexPattern) {

        if (patternKey == null || patternKey.trim().isEmpty()) {
            return false;
        }
        
        if (regexPattern == null || regexPattern.trim().isEmpty()) {
            return false;
        }
        

        if (regexPattern.length() > 500) {
            AUDIT_LOGGER.warning("Regex pattern too long: " + patternKey);
            return false;
        }
        

        String[] disallowedPatterns = {
            "(?:", "\\p{", "\\x", "\\u", "\\N", 
            "\\k<", "\\g{", "(?#", "(?="
        };
        
        for (String dangerousPattern : disallowedPatterns) {
            if (regexPattern.contains(dangerousPattern)) {
                AUDIT_LOGGER.warning("Potentially unsafe regex pattern detected: " + patternKey);
                return false;
            }
        }
        
        return true;
    }
    





    public LogSourceConfiguration getConfiguration(String patternKey) {
        return configurationCache.get(patternKey);
    }
}