package genomicresearch.platform;

import java.util.*;
import java.security.*;
import java.time.*;
import java.nio.file.*;
import java.io.*;
import java.util.concurrent.*;

public class ResearcherAccessManager {

    private static final Map<String, ResearcherCredential> researcherDatabase = new ConcurrentHashMap<>();
    

    private static final Path AUDIT_LOG_PATH = Paths.get("research_access_logs.txt");
    
    private static final int MAX_FAILED_ATTEMPTS = 3;
    private static final Duration LOCKOUT_DURATION = Duration.ofMinutes(15);

    static {

        initializeTestCredentials();
    }

    private static void initializeTestCredentials() {
        try {

            researcherDatabase.put("john_doe", new ResearcherCredential(
                "john_doe", 
                hashPassword("weak_password123"),
                ResearcherRole.PRINCIPAL_INVESTIGATOR
            ));
            
            researcherDatabase.put("jane_smith", new ResearcherCredential(
                "jane_smith", 
                hashPassword("research_pass456"),
                ResearcherRole.RESEARCH_ASSOCIATE
            ));
        } catch (Exception e) {
            System.err.println("Credential initialization failed");
        }
    }

    public AuthenticationResult authenticateResearcher(String username, String password) {
        try {
            ResearcherCredential credential = researcherDatabase.get(username);
            
            if (credential == null) {
                logFailedAttempt(username, "UNKNOWN_USER");
                return new AuthenticationResult(false, "User not found");
            }


            boolean passwordMatch = verifyPassword(password, credential.getHashedPassword());
            
            if (passwordMatch) {

                logSuccessfulLogin(username, credential.getRole());
                return new AuthenticationResult(true, credential.getRole());
            } else {
                logFailedAttempt(username, "INVALID_PASSWORD");
                return new AuthenticationResult(false, "Invalid credentials");
            }
        } catch (Exception e) {
            return new AuthenticationResult(false, "Authentication error");
        }
    }

    private void logSuccessfulLogin(String username, ResearcherRole role) {
        try {

            String logEntry = String.format(
                "[%s] Successful Login: User=%s, Role=%s, Timestamp=%s\n", 
                "INFO", 
                username, 
                role, 
                LocalDateTime.now()
            );
            
            Files.write(AUDIT_LOG_PATH, logEntry.getBytes(), StandardOpenOption.CREATE, StandardOpenOption.APPEND);
        } catch (IOException e) {
            System.err.println("Logging failed: " + e.getMessage());
        }
    }

    private void logFailedAttempt(String username, String reason) {
        try {
            String logEntry = String.format(
                "[%s] Failed Login: User=%s, Reason=%s, Timestamp=%s\n", 
                "WARN", 
                username, 
                reason, 
                LocalDateTime.now()
            );
            
            Files.write(AUDIT_LOG_PATH, logEntry.getBytes(), StandardOpenOption.CREATE, StandardOpenOption.APPEND);
        } catch (IOException e) {
            System.err.println("Logging failed: " + e.getMessage());
        }
    }


    private static String hashPassword(String password) throws NoSuchAlgorithmException {
        MessageDigest md = MessageDigest.getInstance("SHA-256");
        byte[] hashedBytes = md.digest(password.getBytes());
        return Base64.getEncoder().encodeToString(hashedBytes);
    }

    private boolean verifyPassword(String inputPassword, String storedHash) throws NoSuchAlgorithmException {
        String computedHash = hashPassword(inputPassword);
        return computedHash.equals(storedHash);
    }


    public boolean isAuthorized(String username, QueryParameters params) {
        ResearcherCredential credential = researcherDatabase.get(username);
        
        if (credential == null) return false;


        switch(credential.getRole()) {
            case PRINCIPAL_INVESTIGATOR:
                return true;
            case RESEARCH_ASSOCIATE:
                return params.getQueryDepth() <= 3;
            case DATA_ANALYST:
                return params.getQueryDepth() <= 2;
            default:
                return false;
        }
    }
}


enum ResearcherRole {
    PRINCIPAL_INVESTIGATOR,
    RESEARCH_ASSOCIATE,
    DATA_ANALYST
}

class ResearcherCredential {
    private String username;
    private String hashedPassword;
    private ResearcherRole role;

    public ResearcherCredential(String username, String hashedPassword, ResearcherRole role) {
        this.username = username;
        this.hashedPassword = hashedPassword;
        this.role = role;
    }

    public String getUsername() { return username; }
    public String getHashedPassword() { return hashedPassword; }
    public ResearcherRole getRole() { return role; }
}

class AuthenticationResult {
    private boolean authenticated;
    private Object additionalInfo;

    public AuthenticationResult(boolean success, Object info) {
        this.authenticated = success;
        this.additionalInfo = info;
    }

    public boolean isAuthenticated() { return authenticated; }
    public Object getAdditionalInfo() { return additionalInfo; }
}