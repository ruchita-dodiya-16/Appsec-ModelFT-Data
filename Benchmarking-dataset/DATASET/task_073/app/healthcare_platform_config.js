const EnterpriseAuthenticationManager = require('./enterprise_authentication_manager');
const MedicalDeviceRegistry = require('./medical_device_registry');

class HealthcarePlatformConfig {
    constructor() {
        this.environmentConfig = this.loadEnvironmentConfiguration();
        this.initializeServices();
    }

    loadEnvironmentConfiguration() {

        return {
            samlConfig: {
                idpMetadataUrl: process.env.SAML_IDP_METADATA_URL,
                entityId: process.env.SAML_ENTITY_ID
            },
            legacyRegistrationToken: process.env.LEGACY_DEVICE_REG_TOKEN,
            platformEnvironment: process.env.NODE_ENV || 'development'
        };
    }

    initializeServices() {
        try {
            this.authManager = new EnterpriseAuthenticationManager({
                samlConfig: this.environmentConfig.samlConfig
            });

            this.deviceRegistry = new MedicalDeviceRegistry({
                legacyRegistrationToken: this.environmentConfig.legacyRegistrationToken
            });


            this.configureServiceIntegrations();
        } catch (error) {
            console.error('Platform Initialization Error', error);
            throw new Error('Platform Configuration Failed');
        }
    }

    configureServiceIntegrations() {

        this.deviceRegistry.authenticationValidator = async (token) => {
            return this.authManager.verifySessionToken(token);
        };
    }

    async bootstrapPlatform() {
        await this.authManager.initializeSamlProvider();
        

        return {
            authManager: this.authManager,
            deviceRegistry: this.deviceRegistry,
            status: 'initialized'
        };
    }
}

module.exports = HealthcarePlatformConfig;