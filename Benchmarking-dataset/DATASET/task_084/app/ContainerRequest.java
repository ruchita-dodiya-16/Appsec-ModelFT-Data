package com.scientificcloud.models;





public class ContainerRequest {
    private String teamId;
    private String containerImage;
    private String initializationScript;
    private ResourceSpecification resourceSpec;

    public ContainerRequest(String teamId, String containerImage, String initScript) {
        this.teamId = teamId;
        this.containerImage = containerImage;
        this.initializationScript = initScript;
        this.resourceSpec = new ResourceSpecification();
    }


    public static class ResourceSpecification {
        private int cpuCores = 4;
        private int memoryGB = 16;
        private int storageGB = 100;

        public void setCpuCores(int cores) {
            this.cpuCores = Math.max(1, Math.min(cores, 64));
        }

        public void setMemory(int memoryGB) {
            this.memoryGB = Math.max(4, Math.min(memoryGB, 512));
        }

        public void setStorage(int storageGB) {
            this.storageGB = Math.max(10, Math.min(storageGB, 2048));
        }

        public int getCpuCores() { return cpuCores; }
        public int getMemoryGB() { return memoryGB; }
        public int getStorageGB() { return storageGB; }
    }


    public String getTeamId() { return teamId; }
    public void setTeamId(String teamId) { this.teamId = teamId; }

    public String getContainerImage() { return containerImage; }
    public void setContainerImage(String containerImage) { this.containerImage = containerImage; }

    public String getInitializationScript() { return initializationScript; }
    public void setInitializationScript(String initializationScript) { 
        this.initializationScript = initializationScript; 
    }

    public ResourceSpecification getResourceSpecification() { return resourceSpec; }
}