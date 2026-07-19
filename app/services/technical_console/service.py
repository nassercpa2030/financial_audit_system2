from __future__ import annotations

from sqlalchemy.orm import Session

from .definitions import TechnicalConsoleDefinitionsMixin
from .helpers import TechnicalConsoleHelpersMixin
from .listings import TechnicalConsoleListingsMixin
from .decision_engine import GoTDecisionEngine


class TechnicalConsoleService(
    TechnicalConsoleDefinitionsMixin,
    TechnicalConsoleListingsMixin,
    TechnicalConsoleHelpersMixin,
):
    def __init__(self, session: Session) -> None:
        self.session = session
        self.decision_engine = GoTDecisionEngine(session)
    
    def evaluate_technical_decision(
        self, 
        candidates: list, 
        criteria: list = None
    ):
        """Evaluate technical decisions using GoT engine."""
        if criteria is None:
            criteria = self.decision_engine.get_default_criteria()
        
        return self.decision_engine.evaluate_candidates(candidates, criteria)
