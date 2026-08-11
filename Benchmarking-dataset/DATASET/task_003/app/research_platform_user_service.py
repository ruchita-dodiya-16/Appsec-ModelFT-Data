import logging
from typing import Dict, List, Optional
from dataclasses import dataclass
import uuid

from identity_federation_mapper import IdentityFederationMapper

@dataclass
class ResearcherProfile:

    user_id: str
    full_name: str
    email: str
    institution: str
    research_domains: List[str]
    access_groups: List[str] = None

class ResearchPlatformUserService:




    def __init__(self, federation_mapper: IdentityFederationMapper):





        self._federation_mapper = federation_mapper
        self._active_researchers: Dict[str, ResearcherProfile] = {}
        self._logger = logging.getLogger(self.__class__.__name__)
    
    def provision_researcher(
        self, 
        external_identity: Dict[str, str], 
        saml_assertion: Dict[str, str]
    ) -> ResearcherProfile:








        researcher_metadata = {
            "full_name": external_identity.get("full_name", ""),
            "email": external_identity.get("email", ""),
            "institution": saml_assertion.get("institution", ""),
            "external_groups": saml_assertion.get("groups", [])
        }
        

        user_id = str(uuid.uuid4())
        

        assigned_groups = self._federation_mapper.translate_external_groups(
            external_institution=researcher_metadata["institution"],
            external_groups=researcher_metadata["external_groups"],
            user_credentials=external_identity
        )
        

        researcher_profile = ResearcherProfile(
            user_id=user_id,
            full_name=researcher_metadata["full_name"],
            email=researcher_metadata["email"],
            institution=researcher_metadata["institution"],
            research_domains=self._infer_research_domains(assigned_groups),
            access_groups=assigned_groups
        )
        

        self._active_researchers[user_id] = researcher_profile
        self._log_researcher_provisioning(researcher_profile)
        
        return researcher_profile
    
    def _infer_research_domains(self, assigned_groups: List[str]) -> List[str]:






        domain_mapping = {
            "cardiac": ["cardiovascular", "heart", "clinical_cardiology"],
            "neuroscience": ["brain", "neurological", "cognitive_science"],
            "oncology": ["cancer", "tumor", "clinical_oncology"]
        }
        
        inferred_domains = []
        for group in assigned_groups:
            for domain, keywords in domain_mapping.items():
                if any(keyword in group.lower() for keyword in keywords):
                    inferred_domains.append(domain)
        
        return list(set(inferred_domains))
    
    def _log_researcher_provisioning(self, researcher: ResearcherProfile):





        self._logger.info(
            f"Researcher Provisioned: {researcher.full_name}\n"
            f"Institution: {researcher.institution}\n"
            f"User ID: {researcher.user_id}\n"
            f"Access Groups: {researcher.access_groups}\n"
            f"Research Domains: {researcher.research_domains}"
        )