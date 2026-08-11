const crypto = require('crypto');
const ResearchCredentialManager = require('./research_credential_manager');

class ResearchDataProcessor {
    constructor(configPath) {
        this._credentialManager = new ResearchCredentialManager(configPath);
        this._anonymizationRules = {

            'patient_id': this._hashIdentifier,
            'medical_record_number': this._hashIdentifier,
            'demographic_data': this._reduceDetailLevel
        };
    }


    _hashIdentifier(identifier, salt) {
        return crypto.createHmac('sha256', salt)
            .update(identifier)
            .digest('hex');
    }


    _reduceDetailLevel(data) {
        const reducedData = { ...data };
        

        if (reducedData.age) {
            reducedData.age_group = this._categorizeAge(reducedData.age);
            delete reducedData.age;
        }


        if (reducedData.zip_code) {
            reducedData.region = reducedData.zip_code.slice(0, 3);
            delete reducedData.zip_code;
        }

        return reducedData;
    }


    _categorizeAge(age) {
        const ageCategories = [
            { min: 0, max: 18, label: 'under_18' },
            { min: 19, max: 35, label: 'young_adult' },
            { min: 36, max: 50, label: 'middle_adult' },
            { min: 51, max: 65, label: 'senior' },
            { min: 66, max: 200, label: 'elderly' }
        ];

        return ageCategories.find(category => 
            age >= category.min && age <= category.max
        ).label;
    }


    anonymizeDataset(dataset, institutionId) {

        const credentials = this._credentialManager.getCredentials(
            institutionId, 
            ['data_anonymization']
        );

        const salt = credentials.apiKeys.anonymizationSalt;
        const anonymizedDataset = dataset.map(record => {
            const processedRecord = { ...record };

            Object.keys(this._anonymizationRules).forEach(field => {
                if (processedRecord[field]) {
                    processedRecord[field] = this._anonymizationRules[field](
                        processedRecord[field], 
                        salt
                    );
                }
            });

            return processedRecord;
        });

        return {
            dataset: anonymizedDataset,
            processingMetadata: {
                timestamp: new Date().toISOString(),
                institutionId: institutionId,
                anonymizationMethod: 'advanced_privacy_preserving'
            }
        };
    }


    validateDataset(dataset) {
        if (!Array.isArray(dataset)) {
            throw new Error('Invalid dataset format');
        }

        const requiredFields = [
            'patient_id', 
            'medical_record_number', 
            'demographic_data'
        ];

        const validationErrors = dataset.flatMap((record, index) => {
            const missingFields = requiredFields.filter(field => !record[field]);
            
            return missingFields.map(field => ({
                index,
                field,
                message: `Missing required field: ${field}`
            }));
        });

        if (validationErrors.length > 0) {
            throw new ValidationError('Dataset validation failed', validationErrors);
        }

        return true;
    }
}


class ValidationError extends Error {
    constructor(message, details) {
        super(message);
        this.name = 'ValidationError';
        this.details = details;
    }
}

module.exports = ResearchDataProcessor;