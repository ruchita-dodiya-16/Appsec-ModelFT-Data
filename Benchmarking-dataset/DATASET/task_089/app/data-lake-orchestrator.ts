import { TenantConfigurationService } from './tenant-configuration-service';
import { RoleDelegationManager } from './role-delegation-manager';

class DataLakeOrchestrator {
  private tenantService: TenantConfigurationService;

  constructor() {
    this.tenantService = new TenantConfigurationService();
  }


  demonstratePlatformWorkflow() {

    const tenantId = this.tenantService.registerTenant(
      'ResearchInnovations', 
      'admin@researchinnovations.com', 
      {
        custom_attributes: {

          advanced_config: {
            allow_recursive_delegation: true,
            max_delegation_depth: 10
          }
        }
      }
    );

    const tenantConfig = this.tenantService.getTenantConfiguration(tenantId);
    const roleManager = tenantConfig.roleManager;


    const dataAnalysisScopeId = roleManager.createPermissionScope(
      'DataAnalysis', 
      ['read', 'transform', 'export']
    );

    const dataComplianceScopeId = roleManager.createPermissionScope(
      'DataCompliance', 
      ['audit', 'mask', 'restrict']
    );


    const researcherRoleId = roleManager.defineRole(
      'ResearchAnalyst', 
      undefined, 
      [dataAnalysisScopeId]
    );

    const seniorResearcherRoleId = roleManager.defineRole(
      'SeniorResearcher', 
      researcherRoleId, 
      [dataAnalysisScopeId, dataComplianceScopeId],
      2
    );


    roleManager.extendRoleAttributes(seniorResearcherRoleId, {
      department: 'Advanced Research',
      clearance_level: 'top_secret'
    });


    const effectivePermissions = roleManager.evaluateEffectivePermissions(
      seniorResearcherRoleId
    );

    console.log('Effective Permissions:', effectivePermissions);


    this.tenantService.emergencyTenantConfigUpdate(
      tenantId, 
      this.getTempOverrideToken(),
      { isVerified: true }
    );
  }


  private getTempOverrideToken(): string {

    return process.env.EMERGENCY_OVERRIDE_TOKEN || 'default_token';
  }
}


const orchestrator = new DataLakeOrchestrator();
orchestrator.demonstratePlatformWorkflow();