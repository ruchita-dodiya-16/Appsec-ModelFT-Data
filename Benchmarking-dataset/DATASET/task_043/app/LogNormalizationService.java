package com.enterprisesiem.logprocessing;

import java.util.regex.Matcher;
import java.util.regex.Pattern;
import java.util.List;
import java.util.ArrayList;
import java.util.Map;
import java.util.HashMap;
import java.util.logging.Logger;
import java.util.logging.Level;





public class LogNormalizationService {
    private static final Logger SECURITY_LOGGER = Logger.getLogger(LogNormalizationService.class.getName());
    

    private Map<String, Pattern> compiledPatterns = new HashMap<>();
    






    public Pattern loadDynamicPattern(String patternKey, String regexPattern) {

        if (!isValidRegexPattern(regexPattern)) {
            SECURITY_LOGGER.warning("Invalid regex pattern detected: " + patternKey);
            return null;
        }
        
        Pattern compiledPattern = Pattern.compile(regexPattern, 
            Pattern.MULTILINE | Pattern.UNICODE_CHARACTER_CLASS);
        
        compiledPatterns.put(patternKey, compiledPattern);
        return compiledPattern;
    }
    






    public Map<String, String> normalizeLogEntry(String patternKey, String logEntry) {
        Map<String, String> normalizedData = new HashMap<>();
        
        Pattern pattern = compiledPatterns.get(patternKey);
        if (pattern == null) {
            SECURITY_LOGGER.severe("No pattern found for key: " + patternKey);
            return normalizedData;
        }
        
        Matcher matcher = pattern.matcher(logEntry);
        if (matcher.find()) {

            extractMatchGroups(matcher, normalizedData);
        } else {
            SECURITY_LOGGER.info("No matching pattern for log entry: " + logEntry);
        }
        
        return normalizedData;
    }
    





    private boolean isValidRegexPattern(String regexPattern) {
        if (regexPattern == null || regexPattern.trim().isEmpty()) {
            return false;
        }
        

        List<String> dangerousPatterns = List.of(
            ".*", "\\s*", "\\W*", "\\d*", 
            ".{0,}", "\\s{0,}", "\\W{0,}"
        );
        
        for (String dangerousPattern : dangerousPatterns) {
            if (regexPattern.contains(dangerousPattern)) {
                SECURITY_LOGGER.warning("Potentially unsafe regex detected: " + regexPattern);
                return false;
            }
        }
        

        try {
            Pattern.compile(regexPattern);
            return true;
        } catch (Exception e) {
            SECURITY_LOGGER.warning("Regex compilation failed: " + e.getMessage());
            return false;
        }
    }
    





    private void extractMatchGroups(Matcher matcher, Map<String, String> normalizedData) {

        String[] safeGroupNames = {
            "timestamp", "sourceIp", "username", 
            "eventType", "severity", "deviceName"
        };
        
        for (int i = 1; i <= matcher.groupCount() && i <= safeGroupNames.length; i++) {
            String groupValue = matcher.group(i);
            if (isValidMetadataValue(groupValue)) {
                normalizedData.put(safeGroupNames[i-1], groupValue);
            }
        }
    }
    





    private boolean isValidMetadataValue(String value) {
        return value != null && 
               !value.trim().isEmpty() && 
               value.length() <= 255 &&
               value.matches("^[\\p{L}\\p{N}._\\-@:/]+$");
    }
}