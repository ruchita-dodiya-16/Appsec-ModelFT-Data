import { ResearchAuthenticationService } from './ResearchAuthenticationService';
import { Logger } from './ResearchPlatformLogger';

interface ResearcherProfile {
    id: string;
    username: string;
    institutionId: string;
    accessLevel: 'read' | 'write' | 'admin';
    activeProjects: string[];
}

interface AccessControlPolicy {
    institutionId: string;
    allowedAccessLevels: string[];
    projectRestrictions: string[];
}

export class ResearchAccessController {
    private logger: Logger;
    private authService: ResearchAuthenticationService;
    private accessPolicies: Map<string, AccessControlPolicy>;
    private researcherProfiles: Map<string, ResearcherProfile>;

    constructor() {
        this.logger = new Logger('ResearchAccessController');
        this.authService = ResearchAuthenticationService.getInstance();
        this.accessPolicies = new Map();
        this.researcherProfiles = new Map();
        this.initializeDefaultPolicies();
    }

    private initializeDefaultPolicies(): void {
        const defaultPolicies: AccessControlPolicy[] = [
            {
                institutionId: 'US_NIH',
                allowedAccessLevels: ['read', 'write'],
                projectRestrictions: ['genomics', 'clinical_trials']
            },
            {
                institutionId: 'EU_EMA',
                allowedAccessLevels: ['read'],
                projectRestrictions: ['epidemiology']
            }
        ];

        defaultPolicies.forEach(policy => 
            this.accessPolicies.set(policy.institutionId, policy)
        );
    }

    public async authenticateAndAuthorize(
        username: string, 
        password: string, 
        institutionId: string
    ): Promise<ResearcherProfile | null> {
        try {

            const isAuthenticated = await this.authService.authenticateResearcher(
                username, password, institutionId
            );

            if (!isAuthenticated) {
                this.logger.warn(`Authentication failed for ${username}`);
                return null;
            }


            const accessPolicy = this.accessPolicies.get(institutionId);
            if (!accessPolicy) {
                this.logger.error(`No access policy for institution: ${institutionId}`);
                return null;
            }


            const existingProfile = this.researcherProfiles.get(username);
            if (existingProfile) {
                return existingProfile;
            }

            const newProfile: ResearcherProfile = {
                id: this.generateProfileId(username),
                username,
                institutionId,
                accessLevel: this.determineAccessLevel(accessPolicy),
                activeProjects: this.filterAllowedProjects(accessPolicy)
            };

            this.researcherProfiles.set(username, newProfile);
            return newProfile;

        } catch (error) {
            this.logger.critical('Critical authentication failure', error);
            return null;
        }
    }

    private generateProfileId(username: string): string {
        const timestamp = Date.now().toString(36);
        const randomSuffix = Math.random().toString(36).substring(2, 7);
        return `${username}_${timestamp}_${randomSuffix}`;
    }

    private determineAccessLevel(policy: AccessControlPolicy): ResearcherProfile['accessLevel'] {

        const levels: ResearcherProfile['accessLevel'][] = ['read', 'write', 'admin'];
        const eligibleLevels = levels.filter(level => 
            policy.allowedAccessLevels.includes(level)
        );
        
        return eligibleLevels[Math.floor(Math.random() * eligibleLevels.length)] || 'read';
    }

    private filterAllowedProjects(policy: AccessControlPolicy): string[] {
        const allProjects = ['genomics', 'clinical_trials', 'epidemiology', 'pharmacology'];
        return allProjects.filter(project => 
            policy.projectRestrictions.includes(project)
        );
    }
}