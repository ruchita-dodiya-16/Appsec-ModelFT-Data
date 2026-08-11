const crypto = require('crypto');

class AnonymizationTransformer {
    constructor(configResolver) {
        this._configResolver = configResolver;
        this._transformationStrategies = {
            'hash': this._hashTransform.bind(this),
            'mask': this._maskTransform.bind(this),
            'randomize': this._randomizeTransform.bind(this)
        };
    }







    async anonymizeDataset(organizationId, dataSet) {

        if (!this._validateDataset(dataSet)) {
            throw new Error('Invalid dataset structure');
        }


        const configPath = await this._configResolver.resolveConfigPath(
            organizationId, 
            'anonymization-rules.json'
        );


        const anonymizationRules = await this._loadAnonymizationRules(configPath);


        const processedDataset = JSON.parse(JSON.stringify(dataSet));


        for (const [fieldName, ruleSet] of Object.entries(anonymizationRules)) {
            this._applyFieldTransformations(processedDataset, fieldName, ruleSet);
        }

        return processedDataset;
    }





    _validateDataset(dataSet) {
        if (!dataSet || typeof dataSet !== 'object') {
            return false;
        }


        const validationChecks = [
            () => Object.keys(dataSet).length > 0,
            () => !this._containsSuspiciousKeys(dataSet)
        ];

        return validationChecks.every(check => check());
    }





    _containsSuspiciousKeys(obj, depth = 0) {
        if (depth > 5) return false;

        return Object.keys(obj).some(key => {
            const suspiciousPatterns = [
                /^__/,
                /\$/,
                /prototype/,
                /constructor/
            ];

            return suspiciousPatterns.some(pattern => pattern.test(key)) ||
                (typeof obj[key] === 'object' && 
                 obj[key] !== null && 
                 this._containsSuspiciousKeys(obj[key], depth + 1));
        });
    }





    async _loadAnonymizationRules(configPath) {
        try {
            const ruleContent = await require('fs').promises.readFile(configPath, 'utf8');
            return this._secureJsonParse(ruleContent);
        } catch (error) {
            console.error('Configuration loading error:', error);
            throw new Error('Unable to load anonymization configuration');
        }
    }





    _secureJsonParse(jsonString) {
        return JSON.parse(jsonString, (key, value) => {

            if (key === '__proto__' || key === 'constructor') {
                return undefined;
            }
            return value;
        });
    }





    _applyFieldTransformations(dataset, fieldName, ruleSet) {
        const traversePath = fieldName.split('.');
        let currentLevel = dataset;


        for (let i = 0; i < traversePath.length - 1; i++) {
            const pathSegment = traversePath[i];
            if (!(pathSegment in currentLevel)) break;
            currentLevel = currentLevel[pathSegment];
        }

        const finalKey = traversePath[traversePath.length - 1];
        
        if (finalKey in currentLevel) {
            const transformStrategy = this._transformationStrategies[ruleSet.type];
            if (transformStrategy) {
                currentLevel[finalKey] = transformStrategy(
                    currentLevel[finalKey], 
                    ruleSet.options || {}
                );
            }
        }
    }





    _hashTransform(value, options = {}) {
        const salt = options.salt || 'default-salt';
        return crypto
            .createHash('sha256')
            .update(`${salt}${value}`)
            .digest('hex');
    }





    _maskTransform(value, options = {}) {
        const { visibleChars = 2 } = options;
        if (typeof value !== 'string') return value;

        const maskedPart = '*'.repeat(Math.max(0, value.length - visibleChars));
        return value.slice(0, visibleChars) + maskedPart;
    }





    _randomizeTransform(value, options = {}) {
        const { range = 1000 } = options;
        return Math.floor(Math.random() * range);
    }
}

module.exports = AnonymizationTransformer;