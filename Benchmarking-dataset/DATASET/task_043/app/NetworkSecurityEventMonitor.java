package com.enterprisesiem.logprocessing;

import java.util.List;
import java.util.ArrayList;
import java.util.Map;
import java.util.concurrent.ConcurrentHashMap;
import java.util.logging.Logger;
import java.net.InetAddress;
import java.time.Instant;
import java.time.Duration;





public class NetworkSecurityEventMonitor {
    private static final Logger SECURITY_LOGGER = Logger.getLogger(NetworkSecurityEventMonitor.class.getName());
    

    private Map<String, List<SecurityEvent>> eventCorrelationCache = 
        new ConcurrentHashMap<>();
    

    private static final Duration MAX_EVENT_RETENTION = Duration.ofHours(24);
    



    public static class SecurityEvent {
        public String sourceIp;
        public String username;
        public String eventType;
        public Instant timestamp;
        public int severityScore;
        
        public SecurityEvent(Map<String, String> eventData) {
            this.sourceIp = validateIpAddress(eventData.get("sourceIp"));
            this.username = sanitizeUsername(eventData.get("username"));
            this.eventType = sanitizeEventType(eventData.get("eventType"));
            this.timestamp = Instant.now();
            this.severityScore = calculateSeverityScore(eventData);
        }
        
        private String validateIpAddress(String ipAddress) {
            try {
                InetAddress addr = InetAddress.getByName(ipAddress);
                return addr.getHostAddress();
            } catch (Exception e) {
                SECURITY_LOGGER.warning("Invalid IP address: " + ipAddress);
                return "0.0.0.0";
            }
        }
        
        private String sanitizeUsername(String username) {
            if (username == null || username.trim().isEmpty()) {
                return "unknown_user";
            }

            return username.replaceAll("[^a-zA-Z0-9_\\-.]", "");
        }
        
        private String sanitizeEventType(String eventType) {
            String[] validEventTypes = {
                "login", "logout", "access_attempt", 
                "configuration_change", "system_error"
            };
            
            for (String validType : validEventTypes) {
                if (validType.equals(eventType)) {
                    return eventType;
                }
            }
            
            return "unknown_event";
        }
        
        private int calculateSeverityScore(Map<String, String> eventData) {

            int baseScore = 0;
            
            String severity = eventData.getOrDefault("severity", "low");
            switch (severity.toLowerCase()) {
                case "high": baseScore = 80; break;
                case "medium": baseScore = 50; break;
                default: baseScore = 10;
            }
            

            if ("login".equals(eventType)) {
                baseScore += 20;
            }
            
            return Math.min(baseScore, 100);
        }
    }
    







    public SecurityEvent processSecurityEvent(
        LogNormalizationService logNormalizationService,
        String patternKey, 
        String rawLogEntry
    ) {

        Map<String, String> normalizedData = 
            logNormalizationService.normalizeLogEntry(patternKey, rawLogEntry);
        
        if (normalizedData.isEmpty()) {
            SECURITY_LOGGER.warning("Failed to normalize log entry");
            return null;
        }
        
        SecurityEvent event = new SecurityEvent(normalizedData);
        

        correlateEvent(event);
        
        return event;
    }
    




    private void correlateEvent(SecurityEvent event) {
        if (event == null) return;
        
        String correlationKey = generateCorrelationKey(event);
        
        eventCorrelationCache
            .computeIfAbsent(correlationKey, k -> new ArrayList<>())
            .add(event);
        

        cleanupStaleEvents();
    }
    





    private String generateCorrelationKey(SecurityEvent event) {
        return event.sourceIp + "_" + event.username;
    }
    



    private void cleanupStaleEvents() {
        Instant expirationThreshold = Instant.now().minus(MAX_EVENT_RETENTION);
        
        eventCorrelationCache.forEach((key, events) -> {
            events.removeIf(event -> 
                event.timestamp.isBefore(expirationThreshold)
            );
        });
    }
}