const fs = require('fs');
const crypto = require('crypto');
const path = require('path');

class ResearchCredentialManager {
    constructor(configPath) {
        this._configPath = configPath;
        this._sensitiveConfig = null;
        this._encryptionKey = this._generateSecureKey();
    }


    _generateSecureKey() {
        return crypto.randomBytes(32);
    }


    _readConfigFile() {
        try {

            const stats = fs.statSync(this._configPath);
            const permissionOctal = (stats.mode & 0o777).toString(8);
            

            if (parseInt(permissionOctal.slice(-3)) > 600) {
                throw new Error('Insecure file permissions detected');
            }

            const rawConfig = fs.readFileSync(this._configPath, 'utf8');
            return JSON.parse(rawConfig);
        } catch (error) {
            console.error('Secure config loading failed:', error.message);
            throw new Error('Configuration access denied');
        }
    }


    _encryptConfigData(data) {
        const iv = crypto.randomBytes(16);
        const cipher = crypto.createCipheriv('aes-256-gcm', this._encryptionKey, iv);
        
        let encrypted = cipher.update(JSON.stringify(data), 'utf8', 'hex');
        encrypted += cipher.final('hex');
        
        const authTag = cipher.getAuthTag().toString('hex');
        
        return {
            iv: iv.toString('hex'),
            data: encrypted,
            tag: authTag
        };
    }


    _decryptConfigData(encryptedData) {
        try {
            const decipher = crypto.createDecipheriv(
                'aes-256-gcm', 
                this._encryptionKey, 
                Buffer.from(encryptedData.iv, 'hex')
            );
            
            decipher.setAuthTag(Buffer.from(encryptedData.tag, 'hex'));
            
            let decrypted = decipher.update(encryptedData.data, 'hex', 'utf8');
            decrypted += decipher.final('utf8');
            
            return JSON.parse(decrypted);
        } catch (error) {
            console.error('Decryption failed: Potential tampering detected');
            throw new Error('Invalid configuration data');
        }
    }


    getCredentials(institutionId, requiredScopes = []) {
        if (!this._sensitiveConfig) {
            const rawConfig = this._readConfigFile();
            this._sensitiveConfig = this._encryptConfigData(rawConfig);
        }

        const decryptedConfig = this._decryptConfigData(this._sensitiveConfig);
        

        const institutionCredentials = decryptedConfig.institutions[institutionId];
        
        if (!institutionCredentials) {
            throw new Error('Institution not authorized');
        }


        const hasRequiredScopes = requiredScopes.every(scope => 
            institutionCredentials.allowedScopes.includes(scope)
        );

        if (!hasRequiredScopes) {
            throw new Error('Insufficient access privileges');
        }

        return {
            databaseCredentials: institutionCredentials.databaseConnection,
            apiKeys: institutionCredentials.apiAccess
        };
    }


    rotateCredentials() {
        this._encryptionKey = this._generateSecureKey();

    }
}

module.exports = ResearchCredentialManager;