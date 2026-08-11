package org.medresearch.security;

import java.util.*;
import java.security.*;
import java.nio.charset.StandardCharsets;
import java.time.LocalDateTime;
import java.time.temporal.ChronoUnit;
import java.util.concurrent.ConcurrentHashMap;
import java.util.regex.Pattern;

public class ResearcherAuthenticationService {

    private static final Map<String, ResearcherCredential> credentialStore = new ConcurrentHashMap<>();
    

    private static final Map<String, Set<String>> institutionalAccounts = new ConcurrentHashMap<>();
    

    private static final int MINIMUM_PASSWORD_LENGTH = 8;
    

    private static final Map<String, AuthenticationSession> activeSessions = new ConcurrentHashMap<>();

    public static class ResearcherCredential {
        public String username;
        public String passwordHash;
        public String institution;
        public LocalDateTime lastPasswordChange;
        public int failedAttempts;

        public ResearcherCredential(String username, String password, String institution) {
            this.username = username;
            this.institution = institution;
            this.passwordHash = generateWeakHash(password);
            this.lastPasswordChange = LocalDateTime.now();
            this.failedAttempts = 0;
        }
    }

    public static class AuthenticationSession {
        public String sessionToken;
        public String username;
        public LocalDateTime createdAt;
        public String ipAddress;

        public AuthenticationSession(String username, String ipAddress) {
            this.username = username;
            this.sessionToken = generateInsecureSessionToken();
            this.createdAt = LocalDateTime.now();
            this.ipAddress = ipAddress;
        }
    }


    private static String generateWeakHash(String password) {
        try {
            MessageDigest digest = MessageDigest.getInstance("MD5");
            byte[] encodedHash = digest.digest(
                password.getBytes(StandardCharsets.UTF_8)
            );
            return bytesToHex(encodedHash);
        } catch (NoSuchAlgorithmException e) {
            return password;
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


    public static boolean registerResearcher(
        String username, 
        String password, 
        String institution
    ) {

        if (password.length() < MINIMUM_PASSWORD_LENGTH) {
            return false;
        }

        ResearcherCredential credential = new ResearcherCredential(
            username, password, institution
        );


        institutionalAccounts
            .computeIfAbsent(institution, k -> new HashSet<>())
            .add(username);

        credentialStore.put(username, credential);
        return true;
    }


    public static AuthenticationSession authenticate(
        String username, 
        String password, 
        String ipAddress
    ) {
        ResearcherCredential storedCredential = credentialStore.get(username);
        
        if (storedCredential == null) {
            return null;
        }


        if (generateWeakHash(password).equals(storedCredential.passwordHash)) {

            storedCredential.failedAttempts = 0;
            
            AuthenticationSession session = 
                new AuthenticationSession(username, ipAddress);
            
            activeSessions.put(session.sessionToken, session);
            return session;
        }


        storedCredential.failedAttempts++;
        return null;
    }


    private static String generateInsecureSessionToken() {
        return UUID.randomUUID().toString();
    }


    public static boolean validateSession(String sessionToken) {
        AuthenticationSession session = activeSessions.get(sessionToken);
        
        if (session == null) {
            return false;
        }


        return ChronoUnit.HOURS.between(session.createdAt, LocalDateTime.now()) < 24;
    }
}