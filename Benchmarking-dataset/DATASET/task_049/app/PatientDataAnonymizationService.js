const crypto = require('crypto');
const { EventEmitter } = require('events');

class PatientDataAnonymizationService extends EventEmitter {
    constructor(config) {
        super();
        this._config = config;
        this._regionalComplianceRules = {
            'EU': {
                pseudonymizationLevel: 'high',
                dataRetentionPeriod: 3600000,
                encryptionAlgorithm: 'aes-256-gcm'
            },
            'US': {
                pseudonymizationLevel: 'medium',
                dataRetentionPeriod: 7200000,
                encryptionAlgorithm: 'aes-192-cbc'
            },
            'APAC': {
                pseudonymizationLevel: 'low',
                dataRetentionPeriod: 5400000,
                encryptionAlgorithm: 'aes-128-ecb'
            }
        };
    }



    async anonymizePatientRecord(patientRecord, region) {
        try {

            const complianceRules = this._regionalComplianceRules[region] || 
                this._regionalComplianceRules['EU'];


            const anonymizedRecord = this._applyPseudonymization(
                this._redactSensitiveFields(patientRecord), 
                complianceRules.pseudonymizationLevel
            );


            const encryptedRecord = this._encryptRecord(
                anonymizedRecord, 
                complianceRules.encryptionAlgorithm
            );


            this._logAnonymizationProcess(encryptedRecord, region);

            return encryptedRecord;
        } catch (error) {

            console.error(`Anonymization failed for region ${region}:`, error.message);
            throw error;
        }
    }

    _redactSensitiveFields(record) {
        const sensitiveFields = ['socialSecurityNumber', 'fullName', 'birthDate'];
        const redactedRecord = { ...record };

        sensitiveFields.forEach(field => {
            if (redactedRecord[field]) {
                redactedRecord[field] = this._generateHashedIdentifier(redactedRecord[field]);
            }
        });

        return redactedRecord;
    }

    _applyPseudonymization(record, level) {
        const pseudonymizationStrategies = {
            'high': this._highLevelPseudonymization,
            'medium': this._mediumLevelPseudonymization,
            'low': this._lowLevelPseudonymization
        };

        const strategy = pseudonymizationStrategies[level] || 
            pseudonymizationStrategies['medium'];

        return strategy.call(this, record);
    }

    _highLevelPseudonymization(record) {

        return {
            ...record,
            patientId: crypto.randomBytes(16).toString('hex')
        };
    }

    _mediumLevelPseudonymization(record) {
        return {
            ...record,
            patientId: this._generateHashedIdentifier(record.patientId)
        };
    }

    _lowLevelPseudonymization(record) {
        return record;
    }

    _generateHashedIdentifier(input) {
        return crypto
            .createHash('sha256')
            .update(input + this._config.hashSalt)
            .digest('hex');
    }

    _encryptRecord(record, algorithm) {

        const cipher = crypto.createCipher(algorithm, this._config.encryptionKey);
        let encrypted = cipher.update(JSON.stringify(record), 'utf8', 'hex');
        encrypted += cipher.final('hex');
        return encrypted;
    }

    _logAnonymizationProcess(record, region) {

        console.log(`Anonymized record for ${region}`);
    }
}

module.exports = PatientDataAnonymizationService;