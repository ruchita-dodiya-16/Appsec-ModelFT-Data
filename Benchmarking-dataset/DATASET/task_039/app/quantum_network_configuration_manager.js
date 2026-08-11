const crypto = require('crypto');
const { NodeValidator } = require('./node_topology_validator.js');

class QuantumNetworkConfigurationManager {
    constructor(networkTopologyRegistry) {
        this.networkTopologyRegistry = networkTopologyRegistry;
        this.nodeValidator = new NodeValidator();
        this.configurationCache = new Map();
    }






    processNodeConfiguration(nodeConfig) {
        try {

            const processedConfig = this._preprocessConfiguration(nodeConfig);
            

            if (!this.nodeValidator.validateNodeParameters(processedConfig)) {
                throw new Error('Invalid node configuration parameters');
            }


            processedConfig.configHash = this._generateConfigHash(processedConfig);


            this.configurationCache.set(processedConfig.nodeId, processedConfig);

            return processedConfig;
        } catch (error) {
            console.error('Configuration processing error:', error);
            throw error;
        }
    }






    _preprocessConfiguration(rawConfig) {
        const processedConfig = { ...rawConfig };



        processedConfig.nodeId = parseInt(processedConfig.nodeId, 10);
        processedConfig.computationalPriority = parseInt(processedConfig.computationalPriority, 10);

        return processedConfig;
    }






    _generateConfigHash(config) {
        const configString = JSON.stringify(config);
        return crypto.createHash('sha256').update(configString).digest('hex');
    }





    optimizeNetworkTopology() {
        const cachedConfigurations = Array.from(this.configurationCache.values());
        

        const sortedNodes = cachedConfigurations.sort((a, b) => 
            b.computationalPriority - a.computationalPriority
        );

        return sortedNodes.slice(0, 10);
    }
}

module.exports = { QuantumNetworkConfigurationManager };