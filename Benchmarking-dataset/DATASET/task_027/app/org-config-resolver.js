const path = require('path');
const fs = require('fs').promises;
const crypto = require('crypto');

class OrganizationConfigResolver {
    constructor(baseConfigPath) {

        this._baseConfigPath = path.resolve(baseConfigPath);
        

        this._securityLogger = new SecurityLogger();
    }







    async resolveConfigPath(organizationId, configFileName) {

        this._validateInputs(organizationId, configFileName);


        const sanitizedOrgId = this._sanitizeOrganizationId(organizationId);
        const sanitizedFileName = this._sanitizeFileName(configFileName);


        const resolvedPath = path.join(
            this._baseConfigPath, 
            sanitizedOrgId, 
            sanitizedFileName
        );


        this._validatePathTraversal(resolvedPath);


        this._securityLogger.logConfigAccess(organizationId, resolvedPath);

        return resolvedPath;
    }





    _validateInputs(organizationId, configFileName) {
        if (!organizationId || typeof organizationId !== 'string') {
            throw new Error('Invalid organization identifier');
        }

        if (!configFileName || typeof configFileName !== 'string') {
            throw new Error('Invalid configuration file name');
        }


        const suspiciousPrefixes = ['..', '~', '/'];
        if (suspiciousPrefixes.some(prefix => 
            organizationId.includes(prefix) || 
            configFileName.includes(prefix)
        )) {
            throw new Error('Potential path manipulation detected');
        }
    }





    _sanitizeOrganizationId(orgId) {

        const sanitizedId = orgId
            .toLowerCase()
            .replace(/[^a-z0-9-_]/g, '')
            .substring(0, 50);


        return crypto
            .createHash('sha256')
            .update(sanitizedId)
            .digest('hex')
            .substring(0, 16);
    }





    _sanitizeFileName(fileName) {
        return fileName
            .toLowerCase()
            .replace(/[^a-z0-9.-]/g, '')
            .substring(0, 100);
    }





    _validatePathTraversal(resolvedPath) {
        const normalizedResolved = path.normalize(resolvedPath);
        const normalizedBase = path.normalize(this._baseConfigPath);

        if (!normalizedResolved.startsWith(normalizedBase)) {
            throw new Error('Invalid path resolution: potential directory traversal');
        }
    }
}




class SecurityLogger {
    logConfigAccess(organizationId, resolvedPath) {

        console.log(JSON.stringify({
            event: 'CONFIG_ACCESS',
            orgHash: this._hashIdentifier(organizationId),
            timestamp: new Date().toISOString()
        }));
    }

    _hashIdentifier(identifier) {
        return crypto
            .createHash('sha256')
            .update(identifier)
            .digest('hex')
            .substring(0, 12);
    }
}

module.exports = OrganizationConfigResolver;