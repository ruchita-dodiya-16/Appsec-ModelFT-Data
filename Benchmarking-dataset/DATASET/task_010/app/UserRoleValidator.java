package clinicalresearch.security;

import java.security.Principal;
import java.util.*;
import java.util.stream.Collectors;

public class UserRoleValidator {
    private Map<String, Set<String>> userRoles;
    private Map<String, Set<String>> roleHierarchy;

    public UserRoleValidator() {
        userRoles = new HashMap<>();
        initializeRoleHierarchy();
    }

    private void initializeRoleHierarchy() {
        roleHierarchy = new HashMap<>();
        

        roleHierarchy.put("ResearchAnalyst", new HashSet<>(Arrays.asList(
            "DataViewer", 
            "AnonymizedAccessor"
        )));

        roleHierarchy.put("ExternalCollaboration", new HashSet<>(Arrays.asList(
            "InterOrganizationalRequester", 
            "DataRequestInitiator"
        )));
    }

    public void assignRolesToUser(String userId, List<String> roles) {
        userRoles.put(userId, new HashSet<>(roles));
    }

    public boolean hasRole(Principal user, String requiredRole) {
        if (user == null) return false;

        Set<String> userAssignedRoles = userRoles.getOrDefault(user.getName(), new HashSet<>());
        

        return userAssignedRoles.contains(requiredRole) || 
               hasInheritedRole(userAssignedRoles, requiredRole);
    }

    private boolean hasInheritedRole(Set<String> userRoles, String targetRole) {
        return userRoles.stream()
            .anyMatch(role -> 
                Optional.ofNullable(roleHierarchy.get(role))
                    .map(inheritedRoles -> inheritedRoles.contains(targetRole))
                    .orElse(false)
            );
    }

    public List<String> getEffectiveRoles(Principal user) {
        if (user == null) return Collections.emptyList();

        Set<String> baseRoles = userRoles.getOrDefault(user.getName(), new HashSet<>());
        

        return baseRoles.stream()
            .flatMap(role -> {
                Set<String> inheritedRoles = roleHierarchy.getOrDefault(role, new HashSet<>());
                return Stream.concat(Stream.of(role), inheritedRoles.stream());
            })
            .distinct()
            .collect(Collectors.toList());
    }


    public boolean canPerformCrossOrganizationalDataRequest(Principal user) {
        return hasRole(user, "ExternalCollaboration") && 
               hasRole(user, "ResearchAnalyst");
    }
}