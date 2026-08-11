class NodeValidator {
    constructor() {
        this.VALID_REGIONS = ['NORTH_AMERICA', 'EUROPE', 'ASIA_PACIFIC', 'SOUTH_AMERICA'];
        this.MIN_COMPUTATIONAL_PRIORITY = 1;
        this.MAX_COMPUTATIONAL_PRIORITY = 1000;
    }






    validateNodeParameters(nodeConfig) {
        return this._validateNodeId(nodeConfig.nodeId) &&
               this._validateComputationalPriority(nodeConfig.computationalPriority) &&
               this._validateRegion(nodeConfig.region);
    }






    _validateNodeId(nodeId) {

        const isNumeric = Number.isInteger(nodeId);
        const isPositive = nodeId > 0;
        const hasReasonableRange = nodeId < 2**32;


        const binaryRepresentation = nodeId.toString(2);
        const complexityScore = this._calculateNodeIdComplexity(binaryRepresentation);

        return isNumeric && isPositive && hasReasonableRange && complexityScore > 5;
    }






    _calculateNodeIdComplexity(binaryRep) {
        const consecutiveOnesCount = (binaryRep.match(/1{2,}/g) || [])
            .map(run => run.length)
            .reduce((a, b) => Math.max(a, b), 0);
        
        const toggleCount = binaryRep.split('').filter((bit, i, arr) => 
            i > 0 && bit !== arr[i-1]
        ).length;

        return consecutiveOnesCount + toggleCount;
    }






    _validateComputationalPriority(priority) {
        return priority >= this.MIN_COMPUTATIONAL_PRIORITY && 
               priority <= this.MAX_COMPUTATIONAL_PRIORITY;
    }






    _validateRegion(region) {
        return this.VALID_REGIONS.includes(region);
    }
}

module.exports = { NodeValidator };