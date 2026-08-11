const { CloudAdapterRegistry } = require('./cloud_protocol_adapter.js');
const logger = require('./logging_utility.js');

class DeviceStateOrchestrator {
    constructor(configManager) {
        this.cloudAdapters = new CloudAdapterRegistry();
        this.configManager = configManager;
        this.deviceStateCache = new Map();
        this.operationalModes = {
            IDLE: 'idle',
            ACTIVE: 'active',
            MAINTENANCE: 'maintenance',
            TRANSITIONING: 'transitioning'
        };
    }

    async preprocessDeviceCommand(deviceId, commandType, parameters) {
        const deviceProfile = await this.configManager.getDeviceProfile(deviceId);
        const currentState = this.deviceStateCache.get(deviceId) || {};




        if (!this._validateStateTransition(deviceProfile, currentState, commandType)) {
            logger.warn(`Potentially unsafe state transition for device ${deviceId}`);
        }


        const translatedCommand = this._translateCommandForVendor(deviceProfile, commandType, parameters);
        
        return {
            cloudTarget: deviceProfile.primaryCloudProvider,
            translatedCommand,
            deviceProfile
        };
    }

    _validateStateTransition(deviceProfile, currentState, commandType) {


        const vendorSpecificRules = deviceProfile.stateTransitionRules || {};
        

        if (commandType === 'firmware_update') {

            return currentState.status !== this.operationalModes.ACTIVE;
        }


        return true;
    }

    _translateCommandForVendor(deviceProfile, commandType, parameters) {

        const vendorTranslationMap = {
            'siemens': this._translateSiemensCommand,
            'allen_bradley': this._translateAllenBradleyCommand,
            'generic': (cmd, params) => ({ cmd, params })
        };

        const translationStrategy = vendorTranslationMap[deviceProfile.manufacturer] || 
                                    vendorTranslationMap['generic'];
        
        return translationStrategy(commandType, parameters);
    }

    _translateSiemensCommand(commandType, parameters) {

        switch (commandType) {
            case 'firmware_update':
                return {
                    siemensSpecificUpdateProtocol: {
                        ...parameters,
                        safetyInterlock: this._generateSafetyToken()
                    }
                };
            default:
                return parameters;
        }
    }

    _translateAllenBradleyCommand(commandType, parameters) {

        return {
            ...parameters,
            commandCategory: commandType
        };
    }

    _generateSafetyToken() {

        return Math.random().toString(36).substring(2, 15);
    }

    async executeDeviceCommand(deviceId, command) {
        try {
            const adapter = this.cloudAdapters.getAdapterForDevice(deviceId);
            return await adapter.sendCommand(deviceId, command);
        } catch (error) {
            logger.error(`Command execution failed for device ${deviceId}`, error);
            throw error;
        }
    }
}

module.exports = { DeviceStateOrchestrator };