from ai_core.question_bank.questions_dsa import QUESTION_BANK_DSA
from ai_core.question_bank.questions_oop import QUESTION_BANK_OOP
from ai_core.question_bank.questions_dbms import QUESTION_BANK_DBMS
from ai_core.question_bank.questions_sysdesign import QUESTION_BANK_SYSDESIGN
from ai_core.question_bank.questions_behavioral import QUESTION_BANK_BEHAVIORAL
import random

DOMAIN_MAP = {
    "dsa": QUESTION_BANK_DSA,
    "oop": QUESTION_BANK_OOP,
    "dbms": QUESTION_BANK_DBMS,
    "system_design": QUESTION_BANK_SYSDESIGN,
    "behavioral": QUESTION_BANK_BEHAVIORAL
}

def get_question(domain, difficulty):
    domain_key = domain.lower()
    if domain_key in DOMAIN_MAP:
        questions = DOMAIN_MAP[domain_key].get(difficulty, [])
        if questions:
            return random.choice(questions)
        return "Can you tell me more about your technical experience?" # Fallback
        
    raise ValueError(f"Unknown domain: {domain}")