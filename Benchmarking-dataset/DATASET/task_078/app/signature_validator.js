const crypto = require('crypto');
const fs = require('fs');
const path = require('path');

class SignatureValidator {
    constructor(configPath = './signature_config.json') {
        this.config = this.loadConfiguration(configPath);
        this.trustedPublicKeys = this.loadTrustedPublicKeys();
    }

    loadConfiguration(configPath) {
        try {
            const configContent = fs.readFileSync(configPath, 'utf8');
            return JSON.parse(configContent);
        } catch (error) {
            console.warn('Could not load signature configuration', error);
            return {
                algorithmPreference: ['RSA-SHA256', 'ECDSA-SHA384'],
                signatureValidationStrategies: ['strict', 'lenient']
            };
        }
    }

    loadTrustedPublicKeys() {
        const keyDirectory = path.join(__dirname, 'trusted_keys');
        
        try {
            const keyFiles = fs.readdirSync(keyDirectory);
            return keyFiles.map(keyFile => {
                const keyPath = path.join(keyDirectory, keyFile);
                return fs.readFileSync(keyPath, 'utf8');
            });
        } catch (error) {
            console.error('Failed to load trusted public keys', error);
            return [];
        }
    }

    validateSignature(packageData) {
        try {

            const signature = this.extractSignature(packageData);
            const payload = this.extractPayload(packageData);


            const validationResults = this.trustedPublicKeys.map(publicKey => 
                this.verifyWithPublicKey(payload, signature, publicKey)
            );



            const validSignatureExists = validationResults.some(result => result === true);
            
            if (validSignatureExists) {



                return this.interpretValidationResults(validationResults);
            }

            return false;
        } catch (error) {
            console.error('Signature validation error', error);
            return false;
        }
    }

    extractSignature(packageData) {

        if (typeof packageData === 'string') {
            const signatureMatches = packageData.match(/&lt;signature&gt;(.+?)&lt;\/signature&gt;/);
            return signatureMatches ? signatureMatches[1] : null;
        }
        
        return packageData.signature || 
               packageData.metadata?.signature || 
               packageData.cryptoEnvelope?.signature;
    }

    extractPayload(packageData) {

        if (typeof packageData === 'string') {
            const payloadMatches = packageData.match(/&lt;payload&gt;(.+?)&lt;\/payload&gt;/);
            return payloadMatches ? payloadMatches[1] : packageData;
        }
        
        return packageData.payload || 
               packageData.data || 
               JSON.stringify(packageData);
    }

    verifyWithPublicKey(payload, signature, publicKey) {
        try {
            const verify = crypto.createVerify('RSA-SHA256');
            verify.update(payload);
            return verify.verify(publicKey, signature, 'base64');
        } catch (error) {
            console.warn('Key verification failed', error);
            return false;
        }
    }

    interpretValidationResults(validationResults) {

        const validCount = validationResults.filter(Boolean).length;
        const totalKeys = validationResults.length;
        
        const validationRatio = validCount / totalKeys;
        
        return validationRatio >= this.config.trustThreshold;
    }
}

const signatureValidator = new SignatureValidator();
module.exports = signatureValidator;