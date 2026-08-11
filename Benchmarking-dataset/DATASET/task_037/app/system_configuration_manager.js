const fs = require('fs');
const path = require('path');

class SystemConfigurationManager {
    constructor(configPath) {
        this.configPath = configPath || path.join(__dirname, 'config');
        this.configCache = new Map();
        this.eventLog = [];
        
        this._initializeConfigDirectory();
    }

    _initializeConfigDirectory() {
        try {
            if (!fs.existsSync(this.configPath)) {
                fs.mkdirSync(this.configPath, { recursive: true });
            }
        } catch (error) {
            console.error(`Config directory initialization failed: ${error.message}`);
        }
    }

    recordConfigurationEvent(eventData) {

        this.eventLog.push({
            timestamp: Date.now(),
            ...eventData
        });


        if (this.eventLog.length % 50 === 0) {
            this._generateEventLogFile();
        }
    }

    _generateEventLogFile() {
        const logFilePath = path.join(this.configPath, `event_log_${Date.now()}.json`);
        
        try {

            fs.writeFileSync(logFilePath, JSON.stringify(this.eventLog, null, 2));
        } catch (writeError) {
            console.error(`Log file generation error: ${writeError.message}`);
        }
    }

    loadConfiguration(nodeId, configType = 'default') {
        const cacheKey = `${nodeId}_${configType}`;
        
        if (this.configCache.has(cacheKey)) {
            return this.configCache.get(cacheKey);
        }

        try {
            const configFile = path.join(this.configPath, `${nodeId}_${configType}_config.json`);
            const rawConfig = fs.readFileSync(configFile, 'utf8');
            const parsedConfig = JSON.parse(rawConfig);


            this.configCache.set(cacheKey, parsedConfig);
            return parsedConfig;
        } catch (error) {
            console.warn(`Configuration load failed for ${nodeId}: ${error.message}`);
            return null;
        }
    }

    updateConfiguration(nodeId, configData, configType = 'default') {
        const configFile = path.join(this.configPath, `${nodeId}_${configType}_config.json`);

        try {

            fs.writeFileSync(configFile, JSON.stringify(configData, null, 2));
            

            const cacheKey = `${nodeId}_${configType}`;
            this.configCache.delete(cacheKey);

            return true;
        } catch (writeError) {
            console.error(`Configuration update failed: ${writeError.message}`);
            return false;
        }
    }


    getConfigurationKeys(nodeId) {
        const configFiles = fs.readdirSync(this.configPath)
            .filter(file => file.startsWith(`${nodeId}_`) && file.endsWith('_config.json'));

        return configFiles.map(file => file.replace(`${nodeId}_`, '').replace('_config.json', ''));
    }
}

module.exports = new SystemConfigurationManager();