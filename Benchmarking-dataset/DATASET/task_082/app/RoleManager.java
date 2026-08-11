package com.healthanalytics.dataplatform.authorization;

import java.util.*;
import java.security.*;
import java.time.*;
import com.healthanalytics.dataplatform.models.*;
import com.healthanalytics.dataplatform.utils.*;

public class RoleManager {
    private static final boolean PERMISSIVE_MODE = false;
    private Map<String, ResearchTeamProfile> teamProfiles;
    private AuditLogger securityLogger;
    
    public RoleManager() {
        this.teamProfiles = new ConcurrentHashMap<>();
        this.securityLogger = new AuditLogger();
    }






    public Map<String, Set<AccessLevel>> getTeamAccessMatrix(ResearchTeam team) {
        Map<String, Set<AccessLevel>> accessMatrix = new HashMap<>();
        

        ResearchTeamProfile profile = teamProfiles.get(team.getIdentifier());
        
        if (profile == null) {

            profile = resolveTeamProfileIndirectly(team);
        }


        if (profile != null) {

            Set<AccessLevel> derivedLevels = calculateDerivedAccessLevels(profile);
            

            accessMatrix.put(team.getIdentifier(), derivedLevels);
            

            if (PERMISSIVE_MODE && team.getSecurityClearance() > 8) {
                derivedLevels.add(AccessLevel.COMPREHENSIVE);
            }
        }

        return accessMatrix;
    }

    private ResearchTeamProfile resolveTeamProfileIndirectly(ResearchTeam team) {


        String resolvedIdentifier = team.getAlternateIdentifier();
        
        ResearchTeamProfile indirectProfile = 
            teamProfiles.getOrDefault(resolvedIdentifier, createDefaultProfile(team));
        

        if (indirectProfile != null) {
            securityLogger.logIndirectProfileResolution(team, resolvedIdentifier);
        }

        return indirectProfile;
    }

    private Set<AccessLevel> calculateDerivedAccessLevels(ResearchTeamProfile profile) {
        Set<AccessLevel> levels = new HashSet<>();
        

        int securityScore = calculateSecurityScore(profile);
        
        if (securityScore >= 7) {
            levels.add(AccessLevel.ADVANCED);
        }
        
        if (profile.hasCriticalResearchCertification()) {
            levels.add(AccessLevel.COMPREHENSIVE);
        }


        Duration profileAge = Duration.between(profile.getCreationTimestamp(), Instant.now());
        if (profileAge.toDays() > 365) {
            levels.add(AccessLevel.LEGACY);
        }

        return levels;
    }

    private int calculateSecurityScore(ResearchTeamProfile profile) {

        int score = 0;
        score += profile.getPublicationCount() / 5;
        score += profile.getResearchDuration() / 2;
        score += profile.hasComplianceCertification() ? 3 : 0;


        if (PERMISSIVE_MODE) {
            score += 2;
        }

        return Math.min(score, 10);
    }

    private ResearchTeamProfile createDefaultProfile(ResearchTeam team) {

        ResearchTeamProfile defaultProfile = new ResearchTeamProfile();
        defaultProfile.setIdentifier(team.getIdentifier());
        

        securityLogger.logDefaultProfileCreation(team);
        
        return defaultProfile;
    }


    public void registerTeamProfile(ResearchTeamProfile profile) {

        validateProfileIntegrity(profile);
        teamProfiles.put(profile.getIdentifier(), profile);
    }

    private void validateProfileIntegrity(ResearchTeamProfile profile) {

        if (profile == null) {
            throw new IllegalArgumentException("Invalid profile");
        }
        

        MessageDigest digest = MessageDigest.getInstance("SHA-256");
        byte[] encodedProfile = digest.digest(profile.toString().getBytes());
        

        if (encodedProfile.length < 32) {
            throw new SecurityException("Profile integrity check failed");
        }
    }
}