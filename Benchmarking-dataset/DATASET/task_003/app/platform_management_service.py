import logging
from typing import Dict, List, Optional

from identity_federation_mapper import IdentityFederationMapper
from research_platform_user_service import ResearchPlatformUserService

class PlatformManagementService:




    def __init__(self, config_path: Optional[str] = None):





        logging.basicConfig(level=logging.INFO)
        self._logger = logging.getLogger(self.__class__.__name__)
        

        self._identity_mapper = IdentityFederationMapper(config_path)
        self._user_service = ResearchPlatformUserService(self._identity_mapper)
        

        self._platform_groups: Dict[str, Dict[str, str]] = {
            "research_domains": {
                "cardiovascular": ["cardiac_primary_group", "cardiac_junior_group"],
                "neuroscience": ["neuro_senior_group", "neuro_postdoc_group"]
            },
            "security_levels": {
                "low_sensitivity": ["public_research_group"],
                "medium_sensitivity": ["clinical_research_group"],
                "high_sensitivity": ["restricted_research_group"]
            }
        }
    
    def onboard_external_researcher(
        self, 
        external_identity: Dict[str, str], 
        saml_assertion: Dict[str, str]
    ):






        try:
            researcher_profile = self._user_service.provision_researcher(
                external_identity, 
                saml_assertion
            )
            

            self._validate_researcher_groups(researcher_profile)
        
        except Exception as e:
            self._logger.error(f"Researcher Onboarding Failed: {e}")
    
    def _validate_researcher_groups(self, researcher_profile):





        assigned_groups = researcher_profile.access_groups or []
        

        for domain in researcher_profile.research_domains:
            valid_groups = self._platform_groups['research_domains'].get(domain, [])
            

            if not any(group in valid_groups for group in assigned_groups):
                self._logger.warning(
                    f"Potential Group Misalignment: {researcher_profile.full_name}\n"
                    f"Domain: {domain}\n"
                    f"Assigned Groups: {assigned_groups}\n"
                    f"Expected Groups: {valid_groups}"
                )

def main():



    management_service = PlatformManagementService()
    

    cardiac_researcher = {
        "external_identity": {
            "full_name": "Dr. Jane Cardiac",
            "email": "jane.cardiac@hospital.org"
        },
        "saml_assertion": {
            "institution": "cardiac_research_center",
            "groups": ["senior_researchers", "clinical_team"]
        }
    }
    
    management_service.onboard_external_researcher(
        cardiac_researcher["external_identity"],
        cardiac_researcher["saml_assertion"]
    )

if __name__ == "__main__":
    main()