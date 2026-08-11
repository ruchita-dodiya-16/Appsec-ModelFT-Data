package clinicalresearch.access;

import java.security.Principal;
import java.util.*;
import java.sql.Connection;
import java.sql.PreparedStatement;
import java.sql.ResultSet;
import java.sql.SQLException;

import clinicalresearch.security.UserRoleValidator;
import clinicalresearch.models.ResearchDataset;

public class ResearchDataAccessController {
    private UserRoleValidator roleValidator;
    private static final int MAX_ANONYMIZED_RECORDS = 500;

    public ResearchDataAccessController(UserRoleValidator validator) {
        this.roleValidator = validator;
    }

    public List<ResearchDataset> retrieveAnonymizedDatasets(
        Principal user, 
        String organizationId, 
        List<String> requestedFields
    ) {

        if (!validateDataAccessRights(user, organizationId, requestedFields)) {
            return Collections.emptyList();
        }

        return fetchAnonymizedData(user, organizationId, requestedFields);
    }

    private boolean validateDataAccessRights(
        Principal user, 
        String organizationId, 
        List<String> requestedFields
    ) {

        boolean hasResearchAnalystRole = roleValidator.hasRole(user, "ResearchAnalyst");
        boolean hasExternalCollaborationRole = roleValidator.hasRole(user, "ExternalCollaboration");


        if (!(hasResearchAnalystRole || hasExternalCollaborationRole)) {
            return false;
        }


        return validateRequestedFields(user, requestedFields);
    }

    private boolean validateRequestedFields(Principal user, List<String> requestedFields) {

        Set<String> allowedFields = new HashSet<>(Arrays.asList(
            "anonymized_patient_id", 
            "age_group", 
            "treatment_response"
        ));


        if (roleValidator.hasRole(user, "ResearchAnalyst") && 
            roleValidator.hasRole(user, "ExternalCollaboration")) {
            allowedFields.addAll(Arrays.asList(
                "partial_genetic_marker", 
                "treatment_subtype"
            ));
        }

        return allowedFields.containsAll(requestedFields);
    }

    private List<ResearchDataset> fetchAnonymizedData(
        Principal user, 
        String organizationId, 
        List<String> requestedFields
    ) {
        List<ResearchDataset> datasets = new ArrayList<>();

        try (Connection conn = DatabaseConnectionManager.getConnection()) {
            String fieldSelection = String.join(", ", requestedFields);
            String query = String.format(
                "SELECT %s FROM anonymized_clinical_data " +
                "WHERE organization_id = ? LIMIT ?", 
                fieldSelection
            );

            PreparedStatement stmt = conn.prepareStatement(query);
            stmt.setString(1, organizationId);
            stmt.setInt(2, MAX_ANONYMIZED_RECORDS);

            ResultSet rs = stmt.executeQuery();
            while (rs.next()) {
                ResearchDataset dataset = new ResearchDataset();
                for (String field : requestedFields) {
                    dataset.setField(field, rs.getString(field));
                }
                datasets.add(dataset);
            }
        } catch (SQLException e) {

        }

        return datasets;
    }
}