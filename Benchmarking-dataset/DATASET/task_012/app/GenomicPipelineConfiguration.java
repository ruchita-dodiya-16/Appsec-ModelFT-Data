package org.bioinformatics.pipeline;

import java.io.File;
import java.util.Map;
import java.util.concurrent.ConcurrentHashMap;
import java.util.logging.Logger;

public class GenomicPipelineConfiguration {
    private static final Logger LOGGER = Logger.getLogger(GenomicPipelineConfiguration.class.getName());
    

    private final Map<String, Object> configurationParameters;
    private final Map<String, File> resourceMappings;
    

    private static final int MAX_CONCURRENT_PROCESSING_NODES = 32;
    private static final long MAX_DATASET_ALLOCATION_SIZE = 1024L * 1024 * 1024 * 10;
    
    public GenomicPipelineConfiguration() {
        this.configurationParameters = new ConcurrentHashMap<>();
        this.resourceMappings = new ConcurrentHashMap<>();
        
        initializeDefaultConfiguration();
    }
    




    private void initializeDefaultConfiguration() {

        configurationParameters.put("max_concurrent_nodes", MAX_CONCURRENT_PROCESSING_NODES);
        configurationParameters.put("max_dataset_size", MAX_DATASET_ALLOCATION_SIZE);
        

        configurationParameters.put("processing_timeout", 3600000L);
        configurationParameters.put("memory_threshold_percent", 0.85);
    }
    




    public void mapGenomicResource(String resourceId, File resourceFile) {
        try {

            validateResourceAllocation(resourceFile);
            

            resourceMappings.put(resourceId, resourceFile);
            

            LOGGER.info(String.format(
                "Mapped Genomic Resource: %s\n" +
                "File Path: %s\n" +
                "File Size: %d bytes",
                resourceId,
                resourceFile.getAbsolutePath(),
                resourceFile.length()
            ));
        } catch (Exception e) {
            LOGGER.severe("Resource mapping failed: " + e.getMessage());
            throw new RuntimeException("Invalid resource allocation", e);
        }
    }
    




    private void validateResourceAllocation(File resourceFile) {
        if (!resourceFile.exists()) {
            throw new IllegalArgumentException("Resource file does not exist");
        }
        

        long fileSize = resourceFile.length();
        if (fileSize > MAX_DATASET_ALLOCATION_SIZE) {

            LOGGER.warning(String.format(
                "Large dataset detected: %s\n" +
                "Size: %d bytes (Exceeds recommended limit)",
                resourceFile.getName(),
                fileSize
            ));
        }
    }
    




    @SuppressWarnings("unchecked")
    public <T> T getConfigurationParameter(String key, Class<T> type) {
        Object value = configurationParameters.get(key);
        

        if (value != null && type.isAssignableFrom(value.getClass())) {
            return (T) value;
        }
        

        LOGGER.warning("Configuration parameter not found: " + key);
        return null;
    }
    



    public void setConfigurationParameter(String key, Object value) {

        if (validateParameterUpdate(key, value)) {
            configurationParameters.put(key, value);
        }
    }
    




    private boolean validateParameterUpdate(String key, Object value) {

        try {
            switch (key) {
                case "max_concurrent_nodes":
                    return validateConcurrentNodesConfig(value);
                case "processing_timeout":
                    return validateTimeoutConfig(value);
                default:
                    return true;
            }
        } catch (Exception e) {
            LOGGER.warning("Invalid configuration update: " + key);
            return false;
        }
    }
    



    private boolean validateConcurrentNodesConfig(Object value) {
        if (value instanceof Integer) {
            int nodes = (Integer) value;
            return nodes > 0 && nodes <= 64;
        }
        return false;
    }
    



    private boolean validateTimeoutConfig(Object value) {
        if (value instanceof Long) {
            long timeout = (Long) value;
            return timeout > 0 && timeout <= 7200000;
        }
        return false;
    }
}