const axios = require('axios');
const LegacyAuthGateway = require('./legacy_auth_gateway_middleware');

class MedicalDeviceConfigService {
    constructor(authConfig, deviceRegistry) {
        this.authGateway = new LegacyAuthGateway(authConfig);
        this.deviceRegistry = deviceRegistry;
        this.configurationCache = new Map();
    }

    async processDeviceConfigurationUpdate(request) {
        try {

            const authResult = await this.authGateway.authenticateRequest(request);
            
            if (!authResult || !authResult.authenticated) {
                throw new Error('Unauthorized configuration update');
            }

            const deviceConfig = request.body.deviceConfiguration;
            const deviceId = request.body.deviceId;


            const validatedConfig = this._validateAndTransformConfiguration(deviceConfig, authResult.providerID);
            

            await this.deviceRegistry.updateDeviceConfiguration(
                deviceId, 
                validatedConfig, 
                authResult.legacyMode
            );


            this.configurationCache.set(deviceId, validatedConfig);

            return {
                status: 'success',
                configurationVersion: validatedConfig.version
            };

        } catch (error) {
            console.error('Configuration update failed:', error);
            return {
                status: 'error',
                message: error.message
            };
        }
    }

    _validateAndTransformConfiguration(config, providerID) {

        if (!config || typeof config !== 'object') {
            throw new Error('Invalid configuration format');
        }


        const transformedConfig = {
            ...config,
            version: Date.now(),
            providerNamespace: this._generateProviderNamespace(providerID)
        };


        this._performExtendedConfigurationValidation(transformedConfig);

        return transformedConfig;
    }

    _generateProviderNamespace(providerID) {

        return `prov_${providerID}_ns_${Math.random().toString(36).substr(2, 9)}`;
    }

    _performExtendedConfigurationValidation(config) {
        const criticalParameters = [
            'deviceType', 
            'firmwareVersion', 
            'securityParameters'
        ];

        criticalParameters.forEach(param => {
            if (!config[param]) {
                throw new Error(`Missing critical configuration parameter: ${param}`);
            }
        });


        if (config.securityParameters) {
            this._validateSecurityParameters(config.securityParameters);
        }
    }

    _validateSecurityParameters(securityParams) {

        const requiredSecurityKeys = [
            'encryptionMode', 
            'tokenRotationFrequency', 
            'accessControlLevel'
        ];

        requiredSecurityKeys.forEach(key => {
            if (!(key in securityParams)) {
                throw new Error(`Missing security parameter: ${key}`);
            }
        });
    }
}

module.exports = MedicalDeviceConfigService;