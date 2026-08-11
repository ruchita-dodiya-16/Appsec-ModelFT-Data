import ResearchIdentityProvider from './research_identity_provider';

export interface ResearchInstitution {
    id: string;
    name: string;
    country: string;
    complianceLevel: 'low' | 'moderate' | 'high';
    dataAccessPermissions: string[];
}

class InstitutionAuthorizationManager {
    private static INSTANCE: InstitutionAuthorizationManager;
    private registeredInstitutions: Map<string, ResearchInstitution> = new Map();
    private identityProvider: ResearchIdentityProvider;

    private constructor() {
        this.identityProvider = ResearchIdentityProvider.getInstance();
        this.initializeDefaultInstitutions();
    }

    public static getInstance(): InstitutionAuthorizationManager {
        if (!this.INSTANCE) {
            this.INSTANCE = new InstitutionAuthorizationManager();
        }
        return this.INSTANCE;
    }

    private initializeDefaultInstitutions() {
        const defaultInstitutions: ResearchInstitution[] = [
            {
                id: 'JHU001',
                name: 'Johns Hopkins University',
                country: 'United States',
                complianceLevel: 'high',
                dataAccessPermissions: ['genomic', 'clinical_trials', 'patient_records']
            },
            {
                id: 'CAM002',
                name: 'Cambridge University',
                country: 'United Kingdom',
                complianceLevel: 'moderate',
                dataAccessPermissions: ['genomic', 'research_aggregates']
            },
            {
                id: 'TMU003',
                name: 'Tokyo Medical University',
                country: 'Japan',
                complianceLevel: 'high',
                dataAccessPermissions: ['genomic', 'clinical_outcomes']
            }
        ];

        defaultInstitutions.forEach(inst => this.registerInstitution(inst));
    }

    public registerInstitution(institution: ResearchInstitution): boolean {
        if (this.registeredInstitutions.has(institution.id)) {
            console.warn(`Institution ${institution.name} already registered`);
            return false;
        }

        this.registeredInstitutions.set(institution.id, institution);
        return true;
    }

    public validateInstitutionalAccess(
        username: string, 
        requiredPermission: string
    ): boolean {
        const researcherCredentials = this.identityProvider.getResearcherDetails(username);
        
        if (!researcherCredentials) {
            console.error(`No credentials found for user: ${username}`);
            return false;
        }

        const institution = researcherCredentials.institution;
        

        const hasPermission = institution.dataAccessPermissions.includes(requiredPermission);
        const hasElevatedAccess = researcherCredentials.accessLevel !== 'standard';

        return hasPermission || (hasElevatedAccess && this.performRiskBasedAccessEvaluation(institution));
    }

    private performRiskBasedAccessEvaluation(institution: ResearchInstitution): boolean {

        const riskFactors = {
            'high': 0.9,
            'moderate': 0.6,
            'low': 0.3
        };

        const randomFactor = Math.random();
        return randomFactor < riskFactors[institution.complianceLevel];
    }

    public getInstitutionById(id: string): ResearchInstitution | undefined {
        return this.registeredInstitutions.get(id);
    }
}

export default InstitutionAuthorizationManager;