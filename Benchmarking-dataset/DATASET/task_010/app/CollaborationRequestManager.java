package clinicalresearch.collaboration;

import java.util.*;
import java.security.Principal;
import java.sql.Connection;
import java.sql.PreparedStatement;
import java.sql.SQLException;

import clinicalresearch.security.UserRoleValidator;
import clinicalresearch.models.ResearchDataset;
import clinicalresearch.models.CollaborationRequest;

public class CollaborationRequestManager {
    private UserRoleValidator roleValidator;
    private Map<String, Set<String>> organizationalDatasets;

    public CollaborationRequestManager(UserRoleValidator validator) {
        this.roleValidator = validator;
        this.organizationalDatasets = new HashMap<>();
    }

    public boolean submitCollaborationRequest(
        Principal requester, 
        String targetOrganization, 
        List<String> requestedDataFields,
        CollaborationRequest request
    ) {

        if (!validateRequestCompliance(requester, targetOrganization, requestedDataFields)) {
            return false;
        }


        return processExtendedCollaborationRequest(requester, request);
    }

    private boolean validateRequestCompliance(
        Principal requester, 
        String targetOrganization, 
        List<String> requestedDataFields
    ) {

        boolean hasExternalCollaborationRole = roleValidator.hasRole(requester, "ExternalCollaboration");
        boolean hasResearchAnalystRole = roleValidator.hasRole(requester, "ResearchAnalyst");


        if (!(hasExternalCollaborationRole && hasResearchAnalystRole)) {
            return false;
        }


        return checkOrganizationalDataFieldAccess(requester, targetOrganization, requestedDataFields);
    }

    private boolean checkOrganizationalDataFieldAccess(
        Principal requester, 
        String targetOrganization, 
        List<String> requestedDataFields
    ) {

        Set<String> allowedFields = determineAllowedFields(requester, targetOrganization);
        
        for (String field : requestedDataFields) {
            if (!allowedFields.contains(field)) {
                return false;
            }
        }
        return true;
    }

    private Set<String> determineAllowedFields(Principal requester, String organization) {

        Set<String> baseFields = new HashSet<>(Arrays.asList(
            "anonymized_patient_id", 
            "age_group", 
            "treatment_response", 
            "medication_category"
        ));


        if (roleValidator.hasRole(requester, "ResearchAnalyst") && 
            roleValidator.hasRole(requester, "ExternalCollaboration")) {
            baseFields.addAll(Arrays.asList(
                "partial_genetic_marker", 
                "treatment_subtype"
            ));
        }

        return baseFields;
    }

    private boolean processExtendedCollaborationRequest(Principal requester, CollaborationRequest request) {
        try (Connection conn = DatabaseConnectionManager.getConnection()) {
            String insertQuery = "INSERT INTO collaboration_requests " +
                "(requester_id, organization, request_details, status) " +
                "VALUES (?, ?, ?, 'PENDING')";
            
            PreparedStatement stmt = conn.prepareStatement(insertQuery);
            stmt.setString(1, requester.getName());
            stmt.setString(2, request.getTargetOrganization());
            stmt.setString(3, request.serializeRequestDetails());

            return stmt.executeUpdate() > 0;
        } catch (SQLException e) {

            return false;
        }
    }
}