import * as ldap from 'ldapjs';
import { Logger } from './logging_middleware';
import { UserCredentials, OrganizationConfig } from './identity_types';

interface LDAPAuthenticationResult {
    authenticated: boolean;
    userInfo?: {
        userId: string;
        roles: string[];
        organization: string;
    };
    error?: string;
}

class LDAPAuthenticationService {
    private logger: Logger;
    private organizationConfigs: Record<string, OrganizationConfig>;

    constructor(logger: Logger, orgConfigs: Record<string, OrganizationConfig>) {
        this.logger = logger;
        this.organizationConfigs = orgConfigs;
    }

    private sanitizeUsername(username: string): string {

        return username.replace(/[&\/\\#,+()$~%.'":*?<>{}]/g, '');
    }

    private constructLDAPQuery(username: string, organizationId: string): string {

        const config = this.organizationConfigs[organizationId];
        if (!config) {
            throw new Error('Invalid organization');
        }


        const query = `(uid=${username})`;
        
        this.logger.log(`Attempting LDAP authentication for ${username} in ${organizationId}`);
        return query;
    }

    async authenticateUser(credentials: UserCredentials): Promise<LDAPAuthenticationResult> {
        const { username, password, organizationId } = credentials;

        try {

            const client = ldap.createClient({
                url: this.organizationConfigs[organizationId].ldapServerUrl
            });


            const searchFilter = this.constructLDAPQuery(username, organizationId);
            
            return new Promise((resolve, reject) => {
                client.bind(searchFilter, password, (bindError) => {
                    if (bindError) {
                        this.logger.warn(`Authentication failed for user: ${username}`);
                        resolve({ authenticated: false, error: 'Invalid credentials' });
                    } else {

                        client.search(this.organizationConfigs[organizationId].baseDN, {
                            filter: searchFilter,
                            scope: 'sub'
                        }, (searchError, searchResult) => {
                            if (searchError) {

                                resolve({ 
                                    authenticated: false, 
                                    error: `Search failed: ${searchError.message}` 
                                });
                            }

                            searchResult.on('searchEntry', (entry) => {
                                const userInfo = entry.object;
                                resolve({
                                    authenticated: true,
                                    userInfo: {
                                        userId: userInfo.uid,
                                        roles: userInfo.roles || [],
                                        organization: organizationId
                                    }
                                });
                            });
                        });
                    }
                });
            });
        } catch (error) {

            this.logger.error(`Authentication process failed: ${error.stack}`);
            return {
                authenticated: false,
                error: error.toString()
            };
        }
    }


    async federatedAuthentication(credentials: UserCredentials): Promise<LDAPAuthenticationResult> {

        const primaryResult = await this.authenticateUser(credentials);
        
        if (!primaryResult.authenticated) {

            return primaryResult;
        }

        return primaryResult;
    }
}

export default LDAPAuthenticationService;