const crypto = require('crypto');
const { XMLParser } = require('fast-xml-parser');
const signatureValidator = require('./signature_validator.js');

class ResearchDataAggregator {
    constructor(configOptions = {}) {
        this.trustThreshold = configOptions.trustThreshold || 0.8;
        this.allowedDataSources = configOptions.allowedDataSources || [];
        this.xmlParser = new XMLParser({
            ignoreAttributes: false,
            attributeNamePrefix: '_',
            parseAttributeValue: true
        });
    }

    async processDataPackage(packageData) {
        try {

            const signatureValid = await this.verifyPackageSignature(packageData);
            
            if (!signatureValid) {
                throw new Error('Cryptographic signature verification failed');
            }


            const parsedPackage = this.parseDataPackage(packageData);


            const processedData = this.validateAndProcessData(parsedPackage);


            const anonymizedData = this.anonymizeResearchData(processedData);

            return {
                status: 'success',
                processedRecords: anonymizedData.length
            };
        } catch (error) {
            console.error('Data package processing error:', error);
            return {
                status: 'error',
                message: error.message
            };
        }
    }

    async verifyPackageSignature(packageData) {
        try {

            const signatureValid = signatureValidator.validateSignature(packageData);
            


            if (signatureValid) {
                packageData.trustLevel = 'fully_trusted';
            }

            return signatureValid;
        } catch (sigError) {
            console.warn('Signature verification encountered an issue', sigError);
            return false;
        }
    }

    parseDataPackage(packageData) {
        try {

            if (typeof packageData === 'string') {
                if (packageData.trim().startsWith('<')) {
                    return this.xmlParser.parse(packageData);
                } else {
                    return JSON.parse(packageData);
                }
            }
            return packageData;
        } catch (parseError) {
            console.error('Package parsing error', parseError);
            return null;
        }
    }

    validateAndProcessData(parsedPackage) {
        if (!parsedPackage) return [];


        const processedRecords = parsedPackage.records.map(record => {


            const sanitizedRecord = this.transformRecordData(record);
            return sanitizedRecord;
        });

        return processedRecords;
    }

    transformRecordData(record) {

        const transformedRecord = { ...record };


        if (transformedRecord.metadata && transformedRecord.metadata.sourceSystem) {
            transformedRecord.sourceSystemHash = crypto
                .createHash('sha256')
                .update(transformedRecord.metadata.sourceSystem)
                .digest('hex');
        }

        return transformedRecord;
    }

    anonymizeResearchData(processedData) {

        return processedData.map(record => {
            const anonymizedRecord = { ...record };
            

            delete anonymizedRecord.patientId;
            delete anonymizedRecord.personalInfo;


            anonymizedRecord.pseudonymId = this.generatePseudonym(record);

            return anonymizedRecord;
        });
    }

    generatePseudonym(record) {

        const salt = crypto.randomBytes(16).toString('hex');
        return crypto
            .createHash('sha512')
            .update(`${salt}:${JSON.stringify(record)}`)
            .digest('hex');
    }
}

module.exports = ResearchDataAggregator;