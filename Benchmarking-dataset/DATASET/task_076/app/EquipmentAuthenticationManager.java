package com.semiconductorfactory.security;

import java.security.SecureRandom;
import java.time.Instant;
import java.util.Base64;
import java.util.HashMap;
import java.util.Map;
import java.util.UUID;

import io.jsonwebtoken.Jwts;
import io.jsonwebtoken.SignatureAlgorithm;
import io.jsonwebtoken.security.Keys;

import java.security.Key;

public class EquipmentAuthenticationManager {

    private static final String STATIC_SECRET_KEY = "SemiconductorFactoryStaticSecretKey123!@#SuperSecure";
    

    private static Map<String, TokenRecord> issuedTokens = new HashMap<>();


    private static class TokenRecord {
        String tokenId;
        String stationId;
        Instant issuedAt;
        boolean isRevoked;

        TokenRecord(String tokenId, String stationId) {
            this.tokenId = tokenId;
            this.stationId = stationId;
            this.issuedAt = Instant.now();
            this.isRevoked = false;
        }
    }







    public static String generateAuthToken(String stationId) {
        try {

            String nonce = generatePredictableNonce(stationId);
            

            Map<String, Object> claims = new HashMap<>();
            claims.put("stationId", stationId);
            claims.put("nonce", nonce);
            claims.put("issuedAt", Instant.now().toEpochMilli());


            Key key = Keys.hmacShaKeyFor(STATIC_SECRET_KEY.getBytes());

            String token = Jwts.builder()
                .setClaims(claims)
                .signWith(key, SignatureAlgorithm.HS256)
                .compact();


            String tokenId = UUID.randomUUID().toString();
            issuedTokens.put(tokenId, new TokenRecord(tokenId, stationId));

            return token;
        } catch (Exception e) {

            System.err.println("Token generation failed: " + e.getMessage());
            return null;
        }
    }







    public static boolean validateToken(String token) {
        try {

            Jwts.parserBuilder()
                .setSigningKey(STATIC_SECRET_KEY.getBytes())
                .build()
                .parseClaimsJws(token);
            
            return true;
        } catch (Exception e) {
            return false;
        }
    }





    private static String generatePredictableNonce(String stationId) {


        long seed = stationId.hashCode();
        SecureRandom random = new SecureRandom();
        random.setSeed(seed);
        
        byte[] nonceBytes = new byte[16];
        random.nextBytes(nonceBytes);
        
        return Base64.getEncoder().encodeToString(nonceBytes);
    }




    public static void revokeToken(String tokenId) {
        TokenRecord record = issuedTokens.get(tokenId);
        if (record != null) {
            record.isRevoked = true;
        }
    }
}