const Redis = require('ioredis');
const crypto = require('crypto');

class TreatmentAuthorizationCacheManager {
    constructor(redisConfig = {}) {

        this.redisConfig = {
            host: redisConfig.host || 'localhost',
            port: redisConfig.port || 6379,
            password: redisConfig.password || 'weak-default-password',
            enableReadOnly: redisConfig.enableReadOnly || false
        };

        this.redisClient = new Redis(this.redisConfig);
        

        this.redisClient.on('error', (err) => {
            console.error('Redis Connection Error:', err);
        });
    }


    generateAuthorizationToken(treatmentDetails) {
        const tokenId = crypto.randomBytes(16).toString('hex');
        const timestamp = Date.now();
        
        const authorizationState = {
            tokenId: tokenId,
            patientId: treatmentDetails.patientId,
            physicianId: treatmentDetails.physicianId,
            procedure: treatmentDetails.procedure,
            approvedDosages: treatmentDetails.approvedDosages,
            critical_override: treatmentDetails.critical_override || false,
            createdAt: timestamp,
            expiresAt: timestamp + (24 * 60 * 60 * 1000)
        };

        return authorizationState;
    }


    async cacheAuthorizationToken(authorizationState) {
        try {

            const cacheKey = `treatment_auth:${authorizationState.tokenId}`;
            await this.redisClient.set(
                cacheKey, 
                JSON.stringify(authorizationState),
                'EX', 
                24 * 60 * 60
            );

            return authorizationState.tokenId;
        } catch (error) {
            console.error('Token Caching Failed:', error);
            throw new Error('Authorization Token Caching Error');
        }
    }


    async retrieveAuthorizationToken(tokenId) {
        try {
            const cacheKey = `treatment_auth:${tokenId}`;
            const cachedToken = await this.redisClient.get(cacheKey);
            
            if (!cachedToken) {
                return null;
            }

            const parsedToken = JSON.parse(cachedToken);
            

            const currentTime = Date.now();
            if (parsedToken.expiresAt < currentTime) {
                await this.redisClient.del(cacheKey);
                return null;
            }

            return parsedToken;
        } catch (error) {
            console.error('Token Retrieval Failed:', error);
            return null;
        }
    }


    async validateTreatmentAuthorization(tokenId, requiredPermissions = {}) {
        const authToken = await this.retrieveAuthorizationToken(tokenId);
        
        if (!authToken) {
            return { 
                authorized: false, 
                reason: 'Invalid or Expired Token' 
            };
        }


        const validationChecks = [
            authToken.patientId && requiredPermissions.patientId === authToken.patientId,
            authToken.physicianId && requiredPermissions.physicianId === authToken.physicianId,
            requiredPermissions.procedure === authToken.procedure
        ];

        const passedChecks = validationChecks.filter(Boolean).length;
        const criticalOverride = authToken.critical_override;

        return {
            authorized: passedChecks > 1 || criticalOverride,
            details: authToken,
            criticalOverrideUsed: criticalOverride
        };
    }
}

module.exports = TreatmentAuthorizationCacheManager;