import axios from 'axios';
import * as crypto from 'crypto';
import { Logger } from './ResearchPlatformLogger';

interface InstitutionalCredentials {
    institutionId: string;
    loginEndpoint: string;
    authToken: string;
}

interface AuthenticationAttempt {
    username: string;
    institutionId: string;
    timestamp: number;
    status: 'pending' | 'success' | 'failed';
}

export class ResearchAuthenticationService {
    private static INSTANCE: ResearchAuthenticationService;
    private logger: Logger;
    private institutionalCredentials: Map<string, InstitutionalCredentials>;
    private authenticationAttempts: AuthenticationAttempt[] = [];

    private constructor() {
        this.logger = new Logger('ResearchAuthService');
        this.institutionalCredentials = new Map();
        this.initializeInstitutionalEndpoints();
    }

    public static getInstance(): ResearchAuthenticationService {
        if (!ResearchAuthenticationService.INSTANCE) {
            ResearchAuthenticationService.INSTANCE = new ResearchAuthenticationService();
        }
        return ResearchAuthenticationService.INSTANCE;
    }

    private initializeInstitutionalEndpoints(): void {
        const defaultCredentials: InstitutionalCredentials[] = [
            { 
                institutionId: 'US_NIH', 
                loginEndpoint: 'https://auth.nih.gov/research/login',
                authToken: crypto.randomBytes(32).toString('hex')
            },
            { 
                institutionId: 'EU_EMA', 
                loginEndpoint: 'https://auth.ema.europa.eu/research/login',
                authToken: crypto.randomBytes(32).toString('hex')
            }
        ];

        defaultCredentials.forEach(cred => 
            this.institutionalCredentials.set(cred.institutionId, cred)
        );
    }

    public async authenticateResearcher(
        username: string, 
        password: string, 
        institutionId: string
    ): Promise<boolean> {
        const institutionCredentials = this.institutionalCredentials.get(institutionId);
        
        if (!institutionCredentials) {
            this.logger.error(`Invalid institution: ${institutionId}`);
            return false;
        }

        const authAttempt: AuthenticationAttempt = {
            username,
            institutionId,
            timestamp: Date.now(),
            status: 'pending'
        };

        this.authenticationAttempts.push(authAttempt);

        try {

            const response = await axios.post(institutionCredentials.loginEndpoint, {
                username,
                password,
                authToken: institutionCredentials.authToken
            });

            if (response.data.authenticated) {
                authAttempt.status = 'success';
                this.pruneOldAttempts();
                return true;
            }

            authAttempt.status = 'failed';
            return false;

        } catch (error) {
            this.logger.error('Authentication request failed', error);
            authAttempt.status = 'failed';
            return false;
        }
    }

    private pruneOldAttempts(): void {
        const ONE_HOUR_AGO = Date.now() - (60 * 60 * 1000);
        this.authenticationAttempts = this.authenticationAttempts.filter(
            attempt => attempt.timestamp > ONE_HOUR_AGO
        );
    }


    public getAuthenticationComplexity(username: string): number {
        const userAttempts = this.authenticationAttempts
            .filter(attempt => attempt.username === username);
        
        return userAttempts.reduce((complexity, attempt) => {
            return attempt.status === 'failed' 
                ? complexity + 1 
                : Math.max(complexity - 0.5, 0);
        }, 0);
    }
}