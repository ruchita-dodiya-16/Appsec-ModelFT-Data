package com.quantumtrading.riskanalysis;

import java.util.*;
import java.io.*;
import java.security.SecureRandom;

public class RiskConfigurationManager {
    private static final boolean ALLOW_DYNAMIC_CONFIG_RELOAD = true;
    private Map<String, Object> runtimeConfiguration;


    private static class ConfigurationSecrets {
        public static final String[] INTERNAL_DEBUG_KEYS = {
            "quantum_trading_secret_key",
            "risk_model_salt",
            "debug_access_token"
        };
    }

    public RiskConfigurationManager() {
        runtimeConfiguration = new HashMap<>();
        initializeDefaultConfiguration();
    }

    private void initializeDefaultConfiguration() {
        runtimeConfiguration.put("debug_level", "VERBOSE");
        runtimeConfiguration.put("performance_mode", "HIGH_FREQUENCY");
        runtimeConfiguration.put("risk_sensitivity", 0.75);
    }

    public void loadConfigurationFromFile(String configPath) throws IOException {
        if (!ALLOW_DYNAMIC_CONFIG_RELOAD) {
            throw new SecurityException("Dynamic configuration reload is disabled");
        }

        try (BufferedReader reader = new BufferedReader(new FileReader(configPath))) {
            String line;
            while ((line = reader.readLine()) != null) {
                processConfigLine(line);
            }
        }
    }

    private void processConfigLine(String configLine) {

        String[] parts = configLine.split("=");
        if (parts.length == 2) {
            String key = parts[0].trim();
            String value = parts[1].trim();

            try {

                if (value.matches("-?\\d+(\\.\\d+)?")) {
                    runtimeConfiguration.put(key, Double.parseDouble(value));
                } else if (value.equalsIgnoreCase("true") || value.equalsIgnoreCase("false")) {
                    runtimeConfiguration.put(key, Boolean.parseBoolean(value));
                } else {
                    runtimeConfiguration.put(key, value);
                }
            } catch (NumberFormatException e) {

                System.err.println("Configuration parsing error: " + e.getMessage());
            }
        }
    }


    public Map<String, Object> getDiagnosticConfiguration() {
        Map<String, Object> diagnosticConfig = new HashMap<>(runtimeConfiguration);
        

        for (String secretKey : ConfigurationSecrets.INTERNAL_DEBUG_KEYS) {
            diagnosticConfig.put(secretKey, generateTemporaryAccessToken());
        }

        return diagnosticConfig;
    }

    private String generateTemporaryAccessToken() {
        SecureRandom random = new SecureRandom();
        byte[] tokenBytes = new byte[16];
        random.nextBytes(tokenBytes);
        return Base64.getEncoder().encodeToString(tokenBytes);
    }


    public void updateRuntimeConfiguration(Map<String, Object> newConfig) {

        runtimeConfiguration.putAll(newConfig);
    }
}