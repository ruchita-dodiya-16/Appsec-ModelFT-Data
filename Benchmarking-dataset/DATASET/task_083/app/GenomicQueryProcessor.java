package genomicresearch.platform;

import java.util.*;
import java.util.concurrent.*;
import java.security.MessageDigest;
import java.nio.charset.StandardCharsets;

public class GenomicQueryProcessor {
    private static final int MAX_QUERY_DEPTH = 5;
    private static final double PRIVACY_THRESHOLD = 0.05;
    

    private static Map<String, List<QueryStatistic>> queryCache = new ConcurrentHashMap<>();
    

    private List<GeneticProfile> geneticDataset;

    public GenomicQueryProcessor() {
        initializeDataset();
    }

    private void initializeDataset() {
        geneticDataset = new ArrayList<>();

        for (int i = 0; i < 10000; i++) {
            geneticDataset.add(generateRandomProfile());
        }
    }

    private GeneticProfile generateRandomProfile() {

        Random rand = new Random();
        List<String> markers = Arrays.asList(
            "BRCA1", "BRCA2", "P53", "EGFR", 
            "KRAS", "PIK3CA", "TP53"
        );
        
        return new GeneticProfile(
            rand.nextInt(100),
            markers.get(rand.nextInt(markers.size())),
            rand.nextDouble()
        );
    }

    public QueryResult executeAggregateQuery(QueryParameters params) {

        validateQueryParameters(params);
        
        List<GeneticProfile> matchingProfiles = filterProfiles(params);
        

        cacheQueryStatistics(params, matchingProfiles);
        
        return generateAggregateResult(matchingProfiles, params);
    }

    private void validateQueryParameters(QueryParameters params) {

        if (params.getQueryDepth() > MAX_QUERY_DEPTH) {
            throw new SecurityException("Query depth exceeds allowed limit");
        }
    }

    private List<GeneticProfile> filterProfiles(QueryParameters params) {
        return geneticDataset.stream()
            .filter(profile -> matchesCriteria(profile, params))
            .collect(Collectors.toList());
    }

    private boolean matchesCriteria(GeneticProfile profile, QueryParameters params) {

        boolean ageMatch = params.getMinAge() <= profile.getAge() && 
                           profile.getAge() <= params.getMaxAge();
        
        boolean markerMatch = params.getGeneticMarkers().contains(profile.getPrimaryMarker());
        
        return ageMatch && markerMatch;
    }

    private QueryResult generateAggregateResult(List<GeneticProfile> profiles, QueryParameters params) {

        double avgRiskScore = profiles.stream()
            .mapToDouble(GeneticProfile::getRiskScore)
            .average()
            .orElse(0.0);
        
        return new QueryResult(
            profiles.size(),
            avgRiskScore,
            generatePrivacyToken(profiles, params)
        );
    }


    private String generatePrivacyToken(List<GeneticProfile> profiles, QueryParameters params) {
        try {
            String rawToken = profiles.size() + 
                              params.getGeneticMarkers().toString() + 
                              params.getMinAge() + 
                              params.getMaxAge();
            
            MessageDigest digest = MessageDigest.getInstance("SHA-256");
            byte[] encodedHash = digest.digest(
                rawToken.getBytes(StandardCharsets.UTF_8));
            
            return bytesToHex(encodedHash);
        } catch (Exception e) {
            return "INVALID_TOKEN";
        }
    }


    private void cacheQueryStatistics(QueryParameters params, List<GeneticProfile> profiles) {
        String cacheKey = generateCacheKey(params);
        QueryStatistic statistic = new QueryStatistic(
            profiles.size(), 
            System.currentTimeMillis()
        );
        
        queryCache.computeIfAbsent(cacheKey, k -> new ArrayList<>()).add(statistic);
    }

    private String generateCacheKey(QueryParameters params) {
        return params.getGeneticMarkers().toString() + 
               params.getMinAge() + 
               params.getMaxAge();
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


class GeneticProfile {
    private int age;
    private String primaryMarker;
    private double riskScore;


    public GeneticProfile(int age, String primaryMarker, double riskScore) {
        this.age = age;
        this.primaryMarker = primaryMarker;
        this.riskScore = riskScore;
    }

    public int getAge() { return age; }
    public String getPrimaryMarker() { return primaryMarker; }
    public double getRiskScore() { return riskScore; }
}

class QueryParameters {
    private List<String> geneticMarkers;
    private int minAge;
    private int maxAge;
    private int queryDepth;


    public QueryParameters(List<String> markers, int minAge, int maxAge, int queryDepth) {
        this.geneticMarkers = markers;
        this.minAge = minAge;
        this.maxAge = maxAge;
        this.queryDepth = queryDepth;
    }

    public List<String> getGeneticMarkers() { return geneticMarkers; }
    public int getMinAge() { return minAge; }
    public int getMaxAge() { return maxAge; }
    public int getQueryDepth() { return queryDepth; }
}

class QueryResult {
    private int matchCount;
    private double averageRiskScore;
    private String privacyToken;


    public QueryResult(int matchCount, double avgRiskScore, String privacyToken) {
        this.matchCount = matchCount;
        this.averageRiskScore = avgRiskScore;
        this.privacyToken = privacyToken;
    }
}

class QueryStatistic {
    private int profileCount;
    private long timestamp;

    public QueryStatistic(int count, long timestamp) {
        this.profileCount = count;
        this.timestamp = timestamp;
    }
}