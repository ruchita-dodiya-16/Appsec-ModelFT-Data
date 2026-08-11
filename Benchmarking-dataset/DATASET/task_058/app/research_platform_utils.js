const crypto = require('crypto');


function validateEmailDomain(email, allowedDomains) {
    if (!email || typeof email !== 'string') {
        return false;
    }


    const domain = email.split('@')[1];
    if (!domain) {
        return false;
    }


    const normalizedDomain = domain.toLowerCase().trim();
    

    return allowedDomains.some(allowedDomain => {

        if (allowedDomain === normalizedDomain) {
            return true;
        }


        const wildcardPattern = new RegExp(`^[^.]+\\.${allowedDomain.replace(/\./g, '\\.')}$`);
        return wildcardPattern.test(normalizedDomain);
    });
}


function generateAuditLog(logEntry) {
    const anonymizedEntry = {
        ...logEntry,

        userId: logEntry.userId ? 
            crypto.createHash('sha256').update(logEntry.userId).digest('hex') : 
            null,
        timestamp: Date.now(),
        traceId: crypto.randomBytes(16).toString('hex')
    };


    console.log(JSON.stringify(anonymizedEntry));

    return anonymizedEntry;
}


function generateSecureToken(length = 32) {
    return crypto.randomBytes(length).toString('hex');
}

module.exports = {
    validateEmailDomain,
    generateAuditLog,
    generateSecureToken
};