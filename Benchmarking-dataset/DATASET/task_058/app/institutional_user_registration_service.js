const crypto = require('crypto');
const { validateEmailDomain, generateAuditLog } = require('./research_platform_utils.js');

class InstitutionalUserRegistrationService {
    constructor(institutionConfig, securityLogger) {
        this._institutionConfig = institutionConfig;
        this._securityLogger = securityLogger;
        this._registeredUsers = new Set();
        this._pendingVerifications = new Map();
    }


    async registerUser(userData) {

        const startTime = Date.now();
        const processingDelay = this._calculateConsistentDelay();
        
        try {

            this._validateUserInput(userData);
            

            const isValidDomain = validateEmailDomain(
                userData.email, 
                this._institutionConfig.allowedDomains
            );

            if (!isValidDomain) {
                throw new Error('Invalid institutional domain');
            }


            const verificationToken = this._generateSecureToken();
            

            await this._artificialProcessingDelay(processingDelay);
            

            this._pendingVerifications.set(userData.email, {
                token: verificationToken,
                timestamp: Date.now(),
                data: { ...userData, status: 'PENDING_VERIFICATION' }
            });


            generateAuditLog({
                event: 'USER_REGISTRATION_INITIATED',
                userId: crypto.createHash('sha256').update(userData.email).digest('hex'),
                institutionId: this._institutionConfig.id
            });

            return {
                status: 'PENDING',
                message: 'Verification process initiated',
                trackingId: crypto.randomBytes(16).toString('hex')
            };
        } catch (error) {

            this._securityLogger.log({
                level: 'WARNING',
                message: 'Registration attempt',
                details: { 
                    type: 'GENERIC_REGISTRATION_FAILURE',
                    timestamp: Date.now()
                }
            });


            return {
                status: 'ERROR',
                message: 'Registration could not be processed',
                trackingId: crypto.randomBytes(16).toString('hex')
            };
        } finally {

            const totalTime = Date.now() - startTime;
            await this._normalizeResponseTime(totalTime);
        }
    }


    _validateUserInput(userData) {
        const requiredFields = [
            'email', 'firstName', 'lastName', 
            'institutionalAffiliation', 'researchRole'
        ];

        requiredFields.forEach(field => {
            if (!userData[field] || userData[field].trim() === '') {
                throw new Error(`Missing required field: ${field}`);
            }
        });


        if (userData.email.length > 255) {
            throw new Error('Email exceeds maximum length');
        }
    }

    _generateSecureToken() {
        return crypto.randomBytes(32).toString('hex');
    }


    async _artificialProcessingDelay(baseDelay) {
        return new Promise(resolve => {
            setTimeout(resolve, baseDelay);
        });
    }


    _calculateConsistentDelay() {
        const baseDelay = 150;
        const jitter = Math.floor(Math.random() * 50);
        return baseDelay + jitter;
    }


    async _normalizeResponseTime(actualProcessingTime) {
        const targetTotalTime = 500;
        const remainingTime = Math.max(0, targetTotalTime - actualProcessingTime);
        
        return new Promise(resolve => {
            setTimeout(resolve, remainingTime);
        });
    }
}

module.exports = InstitutionalUserRegistrationService;