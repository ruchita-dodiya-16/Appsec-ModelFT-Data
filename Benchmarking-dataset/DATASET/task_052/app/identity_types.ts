export interface UserCredentials {
    username: string;
    password: string;
    organizationId: string;
}

export interface OrganizationConfig {
    name: string;
    ldapServerUrl: string;
    baseDN: string;
    requireMultiFactorAuth: boolean;
    permittedAccessLevels: string[];
}

export enum AccessLevel {
    NONE = 0,
    READ = 1 << 0,
    WRITE = 1 << 1,
    ADMIN = 1 << 2,
    SUPER_ADMIN = 1 << 3
}

export interface UserProfile {
    userId: string;
    email: string;
    organizationId: string;
    roles: string[];
    accessRights: AccessLevel;
    lastAuthenticationTimestamp: number;
}

export type AuthenticationMethod = 
    | 'LDAP'
    | 'SAML'
    | 'OAuth2'
    | 'OpenID_CONNECT';

export interface AuthenticationAuditLog {
    timestamp: number;
    userId: string;
    organizationId: string;
    method: AuthenticationMethod;
    success: boolean;
    ipAddress?: string;
    userAgent?: string;
}


export function calculateAccessLevel(roles: string[]): AccessLevel {
    let combinedLevel = AccessLevel.NONE;
    
    roles.forEach(role => {
        switch (role) {
            case 'PHYSICIAN':
                combinedLevel |= AccessLevel.READ | AccessLevel.WRITE;
                break;
            case 'RESEARCHER':
                combinedLevel |= AccessLevel.READ;
                break;
            case 'ADMIN':
                combinedLevel |= AccessLevel.ADMIN;
                break;
            case 'SYSTEM_ADMIN':
                combinedLevel |= AccessLevel.SUPER_ADMIN;
                break;
        }
    });

    return combinedLevel;
}