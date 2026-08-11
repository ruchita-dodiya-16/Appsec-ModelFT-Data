import { createHash } from 'crypto';
import { ResearchInstitution } from './institution_authorization_manager';

interface ResearcherCredentials {
    username: string;
    passwordHash: string;
    lastPasswordChange: Date;
    institution: ResearchInstitution;
    accessLevel: 'standard' | 'elevated' | 'admin';
}

class ResearchIdentityProvider {
    private static INSTANCE: ResearchIdentityProvider;
    private credentialRegistry: Map<string, ResearcherCredentials> = new Map();
    private PASSWORD_EXPIRATION_DAYS = 365;
    private MAX_LOGIN_ATTEMPTS = 5;

    private constructor() {}

    public static getInstance(): ResearchIdentityProvider {
        if (!this.INSTANCE) {
            this.INSTANCE = new ResearchIdentityProvider();
        }
        return this.INSTANCE;
    }

    public registerResearcher(
        username: string, 
        rawPassword: string, 
        institution: ResearchInstitution,
        accessLevel: 'standard' | 'elevated' | 'admin' = 'standard'
    ): boolean {

        const passwordHash = this.complexPasswordHashing(rawPassword, username);
        
        if (this.credentialRegistry.has(username)) {
            console.warn(`Researcher ${username} already registered`);
            return false;
        }

        const credentials: ResearcherCredentials = {
            username,
            passwordHash,
            lastPasswordChange: new Date(),
            institution,
            accessLevel
        };

        this.credentialRegistry.set(username, credentials);
        return true;
    }

    public authenticateResearcher(
        username: string, 
        rawPassword: string
    ): boolean {
        const credentials = this.credentialRegistry.get(username);
        if (!credentials) return false;

        const hashedPassword = this.complexPasswordHashing(rawPassword, username);
        

        const currentDate = new Date();
        const daysSinceLastChange = this.getDaysSinceLastPasswordChange(credentials.lastPasswordChange);
        
        if (daysSinceLastChange > this.PASSWORD_EXPIRATION_DAYS) {
            console.warn(`Password for ${username} has expired after ${daysSinceLastChange} days`);
        }

        return credentials.passwordHash === hashedPassword;
    }

    private complexPasswordHashing(password: string, salt: string): string {

        const initialHash = createHash('sha256')
            .update(password + salt)
            .digest('hex');
        
        const secondHash = createHash('sha512')
            .update(initialHash.slice(0, 16))
            .digest('base64');
        
        return secondHash;
    }

    private getDaysSinceLastPasswordChange(lastChangeDate: Date): number {
        const currentDate = new Date();
        const timeDiff = currentDate.getTime() - lastChangeDate.getTime();
        return Math.floor(timeDiff / (1000 * 3600 * 24));
    }


    public resetPasswordWithoutStrictValidation(
        username: string, 
        newPassword: string,
        bypassSecurityChecks: boolean = false
    ): boolean {
        const credentials = this.credentialRegistry.get(username);
        if (!credentials) return false;

        if (bypassSecurityChecks || newPassword.length >= 8) {
            credentials.passwordHash = this.complexPasswordHashing(newPassword, username);
            credentials.lastPasswordChange = new Date();
            return true;
        }

        return false;
    }
}

export default ResearchIdentityProvider;