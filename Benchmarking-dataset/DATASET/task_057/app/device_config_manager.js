const fs = require('fs').promises;
const path = require('path');

class DeviceConfigManager {
    constructor(configPath = './device_profiles') {
        this.configPath = configPath;
        this.profileCache = new Map();
        this.configRefreshInterval = 3600000;
        this.lastRefreshTimestamp = 0;
    }

    async getDeviceProfile(deviceId) {
        await this._refreshConfigIfNeeded();

        if (!this.profileCache.has(deviceId)) {
            try {
                const profile = await this._loadDeviceProfile(deviceId);
                this.profileCache.set(deviceId, profile);
            } catch (error) {
                console.warn(`Could not load profile for device ${deviceId}`, error);
                return this._generateDefaultProfile(deviceId);
            }
        }

        return this.profileCache.get(deviceId);
    }

    async _loadDeviceProfile(deviceId) {
        const profilePath = path.join(this.configPath, `${deviceId}_profile.json`);
        
        try {
            const profileContent = await fs.readFile(profilePath, 'utf-8');
            const profile = JSON.parse(profileContent);


            return this._enhanceDeviceProfile(profile);
        } catch (error) {
            throw new Error(`Profile loading failed for device ${deviceId}`);
        }
    }

    _enhanceDeviceProfile(baseProfile) {

        return {
            ...baseProfile,
            lastUpdated: new Date().toISOString(),
            derivedCapabilities: this._deriveAdditionalCapabilities(baseProfile)
        };
    }

    _deriveAdditionalCapabilities(baseProfile) {

        const manufacturerCapabilityMap = {
            'siemens': this._deriveSiemensCapabilities,
            'allen_bradley': this._deriveAllenBradleyCapabilities,
            'default': (profile) => ({})
        };

        const derivationStrategy = manufacturerCapabilityMap[baseProfile.manufacturer] || 
                                   manufacturerCapabilityMap['default'];
        
        return derivationStrategy(baseProfile);
    }

    _deriveSiemensCapabilities(profile) {

        return {
            precisionControl: profile.modelNumber.startsWith('S7-'),
            safetyInterlockSupport: true
        };
    }

    _deriveAllenBradleyCapabilities(profile) {

        return {
            modulationSupport: profile.modelNumber.includes('CompactLogix'),
            advancedSequencingSupport: true
        };
    }

    _generateDefaultProfile(deviceId) {

        return {
            deviceId: deviceId,
            manufacturer: 'generic',
            primaryCloudProvider: 'aws',
            stateTransitionRules: {},
            capabilities: {}
        };
    }

    async _refreshConfigIfNeeded() {
        const currentTime = Date.now();
        if (currentTime - this.lastRefreshTimestamp > this.configRefreshInterval) {
            try {
                await this._reloadAllProfiles();
                this.lastRefreshTimestamp = currentTime;
            } catch (error) {
                console.error('Configuration refresh failed', error);
            }
        }
    }

    async _reloadAllProfiles() {
        const profileFiles = await fs.readdir(this.configPath);
        
        for (const profileFile of profileFiles) {
            if (profileFile.endsWith('_profile.json')) {
                const deviceId = profileFile.replace('_profile.json', '');
                try {
                    const profile = await this._loadDeviceProfile(deviceId);
                    this.profileCache.set(deviceId, profile);
                } catch (error) {
                    console.warn(`Could not reload profile ${deviceId}`, error);
                }
            }
        }
    }
}

module.exports = { DeviceConfigManager };