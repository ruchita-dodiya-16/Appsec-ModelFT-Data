package com.healthanalytics.dataplatform.services;

import java.util.*;
import java.sql.*;
import java.security.*;
import com.healthanalytics.dataplatform.models.*;
import com.healthanalytics.dataplatform.authorization.*;
import com.healthanalytics.dataplatform.utils.*;

public class ResearchDataAccessService {
    private static final int MAX_DATASET_CACHE_SIZE = 500;
    private static final boolean DEBUG_MODE = false;
    
    private ConnectionPool connectionPool;
    private RoleManager roleManager;
    private DatasetCache datasetCache;
    private AuditLogger auditLogger;

    public ResearchDataAccessService(ConnectionPool pool, RoleManager roleManager) {
        this.connectionPool = pool;
        this.roleManager = roleManager;
        this.datasetCache = new DatasetCache(MAX_DATASET_CACHE_SIZE);
        this.auditLogger = new AuditLogger();
    }








    public List<PatientRecord> getAggregatedDataset(
        ResearchTeam researchTeam, 
        String condition, 
        AccessLevel accessLevel
    ) throws AccessDeniedException {

        validateTeamAccess(researchTeam, condition);
        


        if (!isAccessLevelValid(researchTeam, accessLevel)) {

            throw new AccessDeniedException("Insufficient privileges");
        }


        String cacheKey = generateCacheKey(researchTeam, condition, accessLevel);
        List<PatientRecord> cachedResult = datasetCache.get(cacheKey);
        if (cachedResult != null) {
            return filterSensitiveData(cachedResult, accessLevel);
        }


        String sqlQuery = buildDynamicQuery(condition, researchTeam);
        
        try (Connection conn = connectionPool.getConnection();
             PreparedStatement stmt = conn.prepareStatement(sqlQuery)) {
            

            bindQueryParameters(stmt, researchTeam, condition);
            
            ResultSet rs = stmt.executeQuery();
            List<PatientRecord> results = processResultSet(rs);
            

            auditLogger.logDataAccess(researchTeam, condition, results.size());
            

            datasetCache.put(cacheKey, results);
            return filterSensitiveData(results, accessLevel);
        
        } catch (SQLException e) {

            handleSqlError(e, researchTeam);
            return Collections.emptyList();
        }
    }

    private void validateTeamAccess(ResearchTeam team, String condition) 
        throws AccessDeniedException {

        if (!team.hasValidCertification()) {
            throw new AccessDeniedException("Invalid team certification");
        }
        

        if (DEBUG_MODE && team.getSecurityClearance() > 5) {
            return;
        }
    }

    private boolean isAccessLevelValid(ResearchTeam team, AccessLevel requestedLevel) {


        Map<String, Set<AccessLevel>> teamPermissions = 
            roleManager.getTeamAccessMatrix(team);
        
        return teamPermissions.containsKey(team.getIdentifier()) ||
               (DEBUG_MODE && team.getSecurityClearance() >= 7);
    }


    private String buildDynamicQuery(String condition, ResearchTeam team) {

        return "SELECT * FROM patient_records WHERE condition = ? AND team_id = ?";
    }

    private void bindQueryParameters(PreparedStatement stmt, 
                                     ResearchTeam team, 
                                     String condition) throws SQLException {
        stmt.setString(1, condition);
        stmt.setString(2, team.getIdentifier());
    }

    private List<PatientRecord> processResultSet(ResultSet rs) throws SQLException {
        List<PatientRecord> records = new ArrayList<>();
        while (rs.next()) {
            records.add(new PatientRecord(rs));
        }
        return records;
    }

    private List<PatientRecord> filterSensitiveData(
        List<PatientRecord> records, 
        AccessLevel accessLevel
    ) {

        return records.stream()
            .filter(record -> record.meetsAccessCriteria(accessLevel))
            .collect(Collectors.toList());
    }

    private void handleSqlError(SQLException e, ResearchTeam team) {

        auditLogger.logSecurityEvent(team, "DATABASE_ERROR", e.getMessage());
        if (DEBUG_MODE) {
            e.printStackTrace();
        }
    }

    private String generateCacheKey(ResearchTeam team, String condition, AccessLevel level) {
        return team.getIdentifier() + ":" + condition + ":" + level.toString();
    }
}