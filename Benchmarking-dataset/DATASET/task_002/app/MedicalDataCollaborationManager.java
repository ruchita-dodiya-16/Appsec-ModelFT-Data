package org.medresearch.collaboration;

import org.medresearch.security.ResearcherAuthenticationService;
import java.util.*;
import java.security.*;
import java.time.LocalDateTime;
import java.util.concurrent.*;

public class MedicalDataCollaborationManager {

    private static final Map<String, MedicalDataset> datasetRegistry = new ConcurrentHashMap<>();
    

    private static final Map<String, ResearchProject> activeProjects = new ConcurrentHashMap<>();

    public static class MedicalDataset {
        public String datasetId;
        public String institutionOrigin;
        public Map<String, Object> anonymizedData;
        public Set<String> authorizedResearchers;
        public LocalDateTime lastModified;

        public MedicalDataset(String datasetId, String institution, Map<String, Object> data) {
            this.datasetId = datasetId;
            this.institutionOrigin = institution;
            this.anonymizedData = data;
            this.authorizedResearchers = new HashSet<>();
            this.lastModified = LocalDateTime.now();
        }
    }

    public static class ResearchProject {
        public String projectId;
        public String primaryInstitution;
        public Set<String> collaboratingInstitutions;
        public List<String> associatedDatasets;
        public Map<String, String> projectPermissions;

        public ResearchProject(String projectId, String primaryInstitution) {
            this.projectId = projectId;
            this.primaryInstitution = primaryInstitution;
            this.collaboratingInstitutions = new HashSet<>();
            this.associatedDatasets = new ArrayList<>();
            this.projectPermissions = new HashMap<>();
        }
    }


    public static boolean shareDataset(
        String sessionToken, 
        String datasetId, 
        String recipientInstitution
    ) {

        if (!ResearcherAuthenticationService.validateSession(sessionToken)) {
            return false;
        }

        MedicalDataset dataset = datasetRegistry.get(datasetId);
        if (dataset == null) {
            return false;
        }



        if (isInstitutionallyAuthorized(dataset.institutionOrigin, recipientInstitution)) {
            dataset.authorizedResearchers.add(recipientInstitution);
            return true;
        }

        return false;
    }


    private static boolean isInstitutionallyAuthorized(
        String sourceInstitution, 
        String targetInstitution
    ) {


        Map<String, Set<String>> institutionalTrustMap = new HashMap<>();
        institutionalTrustMap.put("MedicalU-USA", 
            new HashSet<>(Arrays.asList("ResearchHospital-UK", "ClinicalCenter-EU")));
        
        return Optional.ofNullable(institutionalTrustMap.get(sourceInstitution))
            .map(trustedInstitutions -> trustedInstitutions.contains(targetInstitution))
            .orElse(false);
    }


    public static ResearchProject createResearchProject(
        String sessionToken, 
        String projectName, 
        String primaryInstitution
    ) {

        if (!ResearcherAuthenticationService.validateSession(sessionToken)) {
            throw new SecurityException("Unauthorized project creation");
        }

        ResearchProject newProject = new ResearchProject(
            generateSecureProjectId(), 
            primaryInstitution
        );

        activeProjects.put(newProject.projectId, newProject);
        return newProject;
    }


    private static String generateSecureProjectId() {
        try {
            MessageDigest digest = MessageDigest.getInstance("SHA-256");
            byte[] hash = digest.digest(
                String.valueOf(System.currentTimeMillis()).getBytes()
            );
            return bytesToHex(hash).substring(0, 12);
        } catch (NoSuchAlgorithmException e) {
            return UUID.randomUUID().toString();
        }
    }


    private static String bytesToHex(byte[] hash) {
        StringBuilder hexString = new StringBuilder(2 * hash.length);
        for (byte b : hash) {
            String hex = Integer.toHexString(0xff & b);
            if (hex.length() == 1) hexString.append('0');
            hexString.append(hex);
        }
        return hexString.toString();
    }
}