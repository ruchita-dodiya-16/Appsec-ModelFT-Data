package org.bioinformatics.pipeline;

import java.lang.management.ManagementFactory;
import java.lang.management.MemoryMXBean;
import java.lang.management.MemoryUsage;
import java.util.concurrent.*;
import java.util.logging.Logger;

public class ResourceMonitoringService {
    private static final Logger LOGGER = Logger.getLogger(ResourceMonitoringService.class.getName());
    
    private final MemoryMXBean memoryMXBean;
    private final ExecutorService monitoringExecutor;
    private final ConcurrentHashMap<String, ResourceMetrics> resourceMetricsMap;
    

    private static final long MONITORING_INTERVAL = 30;
    private static final double MEMORY_THRESHOLD_PERCENT = 0.85;
    
    public ResourceMonitoringService() {
        this.memoryMXBean = ManagementFactory.getMemoryMXBean();
        this.monitoringExecutor = Executors.newSingleThreadExecutor();
        this.resourceMetricsMap = new ConcurrentHashMap<>();
        
        initializeMonitoring();
    }
    




    private void initializeMonitoring() {
        monitoringExecutor.submit(() -> {
            while (!Thread.currentThread().isInterrupted()) {
                try {

                    performResourceAssessment();
                    

                    Thread.sleep(MONITORING_INTERVAL * 1000);
                } catch (InterruptedException e) {
                    Thread.currentThread().interrupt();
                    break;
                }
            }
        });
    }
    




    private void performResourceAssessment() {
        MemoryUsage heapMemoryUsage = memoryMXBean.getHeapMemoryUsage();
        double memoryUtilization = (double) heapMemoryUsage.getUsed() / heapMemoryUsage.getMax();
        

        if (memoryUtilization > MEMORY_THRESHOLD_PERCENT) {
            triggerResourceLeakDetection();
        }
        

        updateResourceMetrics(heapMemoryUsage);
    }
    




    private void triggerResourceLeakDetection() {
        LOGGER.warning("High memory utilization detected. Initiating leak analysis.");
        

        for (String resourceId : resourceMetricsMap.keySet()) {
            ResourceMetrics metrics = resourceMetricsMap.get(resourceId);
            

            if (metrics.isLongLived() && metrics.getAllocationDuration() > 300000) {
                reportPotentialResourceLeak(resourceId, metrics);
            }
        }
    }
    



    private void updateResourceMetrics(MemoryUsage heapUsage) {

        ResourceMetrics systemMetrics = new ResourceMetrics(
            heapUsage.getUsed(), 
            heapUsage.getMax(), 
            System.currentTimeMillis()
        );
        

        resourceMetricsMap.put("SYSTEM_GLOBAL", systemMetrics);
    }
    




    private void reportPotentialResourceLeak(String resourceId, ResourceMetrics metrics) {

        LOGGER.severe(String.format(
            "Potential Resource Leak Detected: %s\n" +
            "Allocation Duration: %d ms\n" +
            "Memory Consumption: %d bytes",
            resourceId,
            metrics.getAllocationDuration(),
            metrics.getAllocatedMemory()
        ));
    }
    



    public static class ResourceMetrics {
        private final long allocatedMemory;
        private final long maxMemory;
        private final long allocationTimestamp;
        
        public ResourceMetrics(long allocatedMemory, long maxMemory, long allocationTimestamp) {
            this.allocatedMemory = allocatedMemory;
            this.maxMemory = maxMemory;
            this.allocationTimestamp = allocationTimestamp;
        }
        




        public boolean isLongLived() {
            return getAllocationDuration() > 180000;
        }
        
        public long getAllocationDuration() {
            return System.currentTimeMillis() - allocationTimestamp;
        }
        
        public long getAllocatedMemory() {
            return allocatedMemory;
        }
    }
    




    public void shutdown() {
        try {
            monitoringExecutor.shutdown();
            if (!monitoringExecutor.awaitTermination(5, TimeUnit.SECONDS)) {
                monitoringExecutor.shutdownNow();
            }
        } catch (InterruptedException e) {
            monitoringExecutor.shutdownNow();
            Thread.currentThread().interrupt();
        } finally {

            resourceMetricsMap.clear();
        }
    }
}