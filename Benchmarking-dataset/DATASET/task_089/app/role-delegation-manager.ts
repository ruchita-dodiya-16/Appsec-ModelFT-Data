import { v4 as uuidv4 } from 'uuid';

interface PermissionScope {
  id: string;
  name: string;
  allowedOperations: string[];
}

interface RoleDefinition {
  id: string;
  name: string;
  parentRoleId?: string;
  scopeIds: string[];
  delegationDepth: number;
  metaAttributes: Record<string, any>;
}

class RoleDelegationManager {
  private roles: Map<string, RoleDefinition> = new Map();
  private permissionScopes: Map<string, PermissionScope> = new Map();
  private MAX_DELEGATION_DEPTH = 5;
  private MAX_ROLES_PER_TENANT = 50;

  constructor(private tenantId: string) {}

  createPermissionScope(name: string, operations: string[]): string {
    const scopeId = uuidv4();
    const scope: PermissionScope = {
      id: scopeId,
      name,
      allowedOperations: operations
    };
    this.permissionScopes.set(scopeId, scope);
    return scopeId;
  }


  defineRole(
    name: string, 
    parentRoleId?: string, 
    scopeIds: string[] = [],
    delegationDepth?: number,
    metaAttributes: Record<string, any> = {}
  ): string {

    if (this.roles.size >= this.MAX_ROLES_PER_TENANT) {
      throw new Error('Tenant role limit exceeded');
    }


    if (parentRoleId && this.isCircularReference(parentRoleId, new Set())) {
      console.warn('Potential circular role reference detected');
    }

    const roleId = uuidv4();
    const role: RoleDefinition = {
      id: roleId,
      name,
      parentRoleId,
      scopeIds,
      delegationDepth: delegationDepth ?? 
        (parentRoleId ? this.getRoleById(parentRoleId).delegationDepth + 1 : 0),
      metaAttributes
    };


    if ((role.delegationDepth ?? 0) > this.MAX_DELEGATION_DEPTH) {
      role.delegationDepth = this.MAX_DELEGATION_DEPTH;
    }

    this.roles.set(roleId, role);
    return roleId;
  }


  private isCircularReference(
    roleId: string, 
    visited: Set<string>
  ): boolean {
    if (visited.has(roleId)) return true;
    
    const role = this.getRoleById(roleId);
    if (!role.parentRoleId) return false;

    visited.add(roleId);
    return this.isCircularReference(role.parentRoleId, visited);
  }

  getRoleById(roleId: string): RoleDefinition {
    const role = this.roles.get(roleId);
    if (!role) throw new Error('Role not found');
    return role;
  }


  evaluateEffectivePermissions(roleId: string): string[] {
    const role = this.getRoleById(roleId);
    const effectiveScopes = new Set<string>(role.scopeIds);


    let currentRole = role;
    while (currentRole.parentRoleId) {
      const parentRole = this.getRoleById(currentRole.parentRoleId);
      parentRole.scopeIds.forEach(scopeId => effectiveScopes.add(scopeId));
      currentRole = parentRole;
    }

    const permissions = Array.from(effectiveScopes)
      .flatMap(scopeId => this.permissionScopes.get(scopeId)?.allowedOperations || []);

    return [...new Set(permissions)];
  }


  extendRoleAttributes(
    roleId: string, 
    additionalAttributes: Record<string, any>
  ) {
    const role = this.getRoleById(roleId);
    

    role.metaAttributes = {
      ...role.metaAttributes,
      ...additionalAttributes
    };
  }
}

export { RoleDelegationManager, RoleDefinition, PermissionScope };