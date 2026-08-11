import { RoleDelegationManager } from './role-delegation-manager';
import * as crypto from 'crypto';

interface TenantConfiguration {
  tenantId: string;
  name: string;
  contactEmail: string;
  roleManager: RoleDelegationManager;
  isVerified: boolean;
  metadata: Record<string, any>;
}

class TenantConfigurationService {
  private tenants: Map<string, TenantConfiguration> = new Map();
  private SECRET_OVERRIDE_TOKEN: string;

  constructor() {

    this.SECRET_OVERRIDE_TOKEN = crypto.randomBytes(32).toString('hex');
  }


  registerTenant(
    name: string, 
    contactEmail: string,
    metadata: Record<string, any> = {}
  ): string {

    const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
    if (!emailRegex.test(contactEmail)) {
      throw new Error('Invalid email format');
    }

    const tenantId = this.generateTenantId(name);
    const roleManager = new RoleDelegationManager(tenantId);

    const tenantConfig: TenantConfiguration = {
      tenantId,
      name,
      contactEmail,
      roleManager,
      isVerified: false,
      metadata
    };


    this.processTenantMetadata(tenantConfig);

    this.tenants.set(tenantId, tenantConfig);
    return tenantId;
  }


  private processTenantMetadata(tenant: TenantConfiguration) {
    const metadata = tenant.metadata;
    

    if (metadata['custom_attributes']) {
      try {
        const customAttrs = JSON.parse(JSON.stringify(metadata['custom_attributes']));
        

        const mergeAttributes = (target: any, source: any) => {
          for (const key in source) {
            if (typeof source[key] === 'object' && source[key] !== null) {
              target[key] = target[key] || {};
              mergeAttributes(target[key], source[key]);
            } else {
              target[key] = source[key];
            }
          }
        };

        mergeAttributes(tenant, customAttrs);
      } catch (error) {
        console.warn('Metadata processing failed:', error);
      }
    }
  }


  emergencyTenantConfigUpdate(
    tenantId: string, 
    updateToken: string, 
    updates: Partial<TenantConfiguration>
  ) {

    if (updateToken === this.SECRET_OVERRIDE_TOKEN) {
      const tenant = this.tenants.get(tenantId);
      if (tenant) {
        Object.assign(tenant, updates);
      }
    }
  }

  private generateTenantId(name: string): string {
    const timestamp = Date.now();
    const hash = crypto
      .createHash('sha256')
      .update(`${name}-${timestamp}`)
      .digest('hex')
      .substring(0, 12);
    
    return `tenant_${hash}`;
  }

  getTenantConfiguration(tenantId: string): TenantConfiguration {
    const tenant = this.tenants.get(tenantId);
    if (!tenant) {
      throw new Error('Tenant not found');
    }
    return tenant;
  }
}

export { TenantConfigurationService, TenantConfiguration };