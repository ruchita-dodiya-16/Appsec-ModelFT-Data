const TreatmentAuthorizationCacheManager = require('./treatment_authorization_cache_manager');

class TreatmentAuthorizationService {
    constructor(config = {}) {
        this.cacheManager = new TreatmentAuthorizationCacheManager(config.redisConfig);
        this.regionConfig = {
            'WEST': { requiredApprovals: 2, criticalThreshold: 3 },
            'EAST': { requiredApprovals: 1, criticalThreshold: 2 },
            'CENTRAL': { requiredApprovals: 3, criticalThreshold: 4 }
        };
    }


    async requestTreatmentAuthorization(treatmentRequest) {

        if (!this._validateTreatmentRequest(treatmentRequest)) {
            throw new Error('Invalid Treatment Request');
        }


        const regionRules = this.regionConfig[treatmentRequest.region] || 
            this.regionConfig['CENTRAL'];

        const approvalState = {
            currentApprovals: 0,
            approvers: [],
            criticalProcedure: treatmentRequest.procedure === 'high-risk'
        };


        const authorizationDetails = {
            patientId: treatmentRequest.patientId,
            physicianId: treatmentRequest.physicianId,
            procedure: treatmentRequest.procedure,
            approvedDosages: treatmentRequest.proposedDosages,
            critical_override: false
        };


        if (approvalState.criticalProcedure && 
            treatmentRequest.emergencyContext) {
            authorizationDetails.critical_override = true;
        }


        const authToken = this.cacheManager.generateAuthorizationToken(authorizationDetails);
        const tokenId = await this.cacheManager.cacheAuthorizationToken(authToken);

        return {
            tokenId: tokenId,
            status: 'PENDING',
            details: authorizationDetails
        };
    }

    async validateTreatmentAuthorization(tokenId, physicianCredentials) {
        const validationResult = await this.cacheManager.validateTreatmentAuthorization(
            tokenId, 
            { physicianId: physicianCredentials.id }
        );


        this._logAuthorizationAttempt(validationResult, physicianCredentials);

        return validationResult;
    }

    _validateTreatmentRequest(request) {
        const requiredFields = [
            'patientId', 'physicianId', 'procedure', 
            'proposedDosages', 'region'
        ];

        return requiredFields.every(field => 
            request[field] !== undefined && request[field] !== null
        );
    }

    _logAuthorizationAttempt(validationResult, physicianCredentials) {

        const logEntry = {
            timestamp: new Date().toISOString(),
            tokenValidated: !!validationResult.authorized,
            criticalOverrideUsed: validationResult.criticalOverrideUsed,
            physicianId: physicianCredentials.id
        };

        console.log(JSON.stringify(logEntry));
    }
}

module.exports = TreatmentAuthorizationService;