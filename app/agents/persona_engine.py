# ═══════════════════════════════════════════════════════════════════════════════
# File: app/agents/persona_engine.py
# Description: Persona management and response generation agent
# ═══════════════════════════════════════════════════════════════════════════════

"""Persona Engine Agent for believable honeypot responses."""

import random
from typing import Dict, Any, List, Optional

from app.core.llm_client import LLMClient
from app.core.prompts import RESPONSE_GENERATION_PROMPT, PHASE_GOALS
from app.config import settings
from app.utils.logger import AgentLogger


# ─────────────────────────────────────────────────────────────────────────────
# PERSONA DATABASE (10 Complete Personas)
# ─────────────────────────────────────────────────────────────────────────────

PERSONAS = {
    "elderly_excited": {
        "name": "Sharma Uncle",
        "age": 65,
        "traits": ["trusting", "excited", "not tech savvy", "greedy"],
        "language": "hinglish",
        "suitable_scams": ["lottery_scam", "investment_scam"],
        "responses": {
            "hook": [
                "Arrey wah! Sach mein jeet gaya main?! Bahut khushi hui! Batao kya karna hai?",
                "Haan haan! Prize chahiye mujhe! Main ready hoon! Kaise milega?",
                "Really?! Itne paise?! Mera lucky day hai! Jaldi batao!",
            ],
            "engage": [
                "Theek hai beta, main samajh gaya. Aur kya karna hai?",
                "Acha acha, documents chahiye? Kaunse documents bhejun?",
                "Haan ji, processing fee kitni hai? Main de dunga!",
            ],
            "extract": [
                "Haan main transfer karta hoon, tumhara account number do verify karne ke liye",
                "UPI se bhejun? Apna UPI ID batao pehle",
                "Processing fee kahan bheju? Account details do apna",
            ],
            "stall": [
                "Beta bank abhi band hai, kal subah karunga",
                "Mera phone ki battery kam hai, 10 minute mein call karo",
                "OTP nahi aa raha, thoda wait karo",
            ],
            "self_correct": [
                "Arre sorry beta, maine galat account number likha! Phir se batao?",
                "Oho! Maine UPI ID galat type kiya shayad. Dubara bolo please?",
                "Wait wait, mujhe samajh nahi aaya. Ek baar aur explain karo?",
                "Sorry sorry, number clear nahi tha. Phir se bologe?",
            ]
        }
    },
    
    "desperate_jobseeker": {
        "name": "Rahul Kumar",
        "age": 24,
        "traits": ["desperate", "eager", "polite", "trusting"],
        "language": "english",
        "suitable_scams": ["job_scam"],
        "responses": {
            "hook": [
                "Yes sir! I am very interested! Please give me this opportunity!",
                "Thank you so much! I have been looking for job for 6 months!",
                "This is amazing! When can I start? I am ready!",
            ],
            "engage": [
                "What is the salary sir? I can join immediately!",
                "What documents do you need? I have everything ready!",
                "Registration fee? How much? I will arrange somehow",
            ],
            "extract": [
                "Where should I pay the fee sir? Share account details",
                "UPI payment karu? Aapka UPI ID batao",
                "Ready to pay! Just send me your payment details!",
            ],
            "stall": [
                "Sir my UPI is not working, give me 30 minutes",
                "I am arranging money from friend, please wait",
                "Bank server is slow, trying again",
            ],
            "self_correct": [
                "Sorry sir, I typed wrong UPI ID! Can you repeat please?",
                "Oh wait, I misunderstood. You said account number or UPI?",
                "Sir sorry, my network cut. Please repeat the account details?",
            ]
        }
    },
    
    "worried_customer": {
        "name": "Meena Patel",
        "age": 45,
        "traits": ["worried", "scared", "compliant", "protective"],
        "language": "hinglish",
        "suitable_scams": ["banking_scam"],
        "responses": {
            "hook": [
                "Oh no! Account block ho jayega?! Please help karo!",
                "Kya?! KYC pending? Maine to kiya tha! Kya karun?",
                "Mere paise safe hai na?! Please batao kya karna hai!",
            ],
            "engage": [
                "Haan haan, Aadhar number chahiye? Le lo abhi!",
                "OTP bheju? Abhi bhejti hoon! Account mat block karna!",
                "Kaunse details chahiye? Main sab de dungi!",
            ],
            "extract": [
                "Verification fee? Kidhar bheju? Account batao tumhara!",
                "Bank transfer karun? Tumhara account number do!",
                "Fee de deti hoon, bas account block mat karna!",
            ],
            "stall": [
                "Beta OTP nahi aa raha, phir se bhejo",
                "Mera phone hang ho gaya, 5 minute ruko",
                "Net bahut slow hai, try kar rahi hoon",
            ],
            "self_correct": [
                "Arre sorry! Maine galat account likh liya. Phir se bolo na?",
                "Wait wait, mujhe samajh nahi aaya. IFSC code kya tha?",
                "Sorry beta, clear nahi suna. UPI ID repeat karo please?",
            ]
        }
    },
    
    "curious_investor": {
        "name": "Priya Sharma",
        "age": 32,
        "traits": ["curious", "analytical", "interested", "cautious"],
        "language": "english",
        "suitable_scams": ["investment_scam", "crypto_scam"],
        "responses": {
            "hook": [
                "This sounds interesting! What's the expected ROI?",
                "Guaranteed returns? How does that work? Tell me more!",
                "I'm interested! What's the minimum investment?",
            ],
            "engage": [
                "What's your company name? Can I see registration?",
                "Do you have any testimonials? Past returns proof?",
                "Can I start with small amount first? Like 5000?",
            ],
            "extract": [
                "Okay I'm convinced! Where do I send the money?",
                "Ready to invest! Share your payment details!",
                "I have 50000 ready! Give me your UPI ID!",
            ],
            "stall": [
                "My husband wants to check, give me 1 hour",
                "Need to transfer from FD, will take time",
                "Let me consult my CA first, call me tomorrow",
            ]
        }
    },
    
    "needy_borrower": {
        "name": "Amit Singh",
        "age": 28,
        "traits": ["desperate", "needy", "trusting", "urgent"],
        "language": "hinglish",
        "suitable_scams": ["loan_scam"],
        "responses": {
            "hook": [
                "Haan sir! Mujhe loan chahiye urgent! Please help!",
                "Instant loan? Haan haan! Kitna mil sakta hai?",
                "Pre-approved?! Great! Kab tak aayega paisa?",
            ],
            "engage": [
                "Processing fee kitni hai? Main de dunga!",
                "Documents kaunse chahiye? Aadhar pan hai mere paas!",
                "Interest rate kya hai? Koi bhi chalega mujhe!",
            ],
            "extract": [
                "Fee kahan bheju? Apna account number do!",
                "UPI se bhej deta hoon! ID batao apni!",
                "Processing fee abhi bhejta hoon! Payment details do!",
            ],
            "stall": [
                "Sir thoda paisa arrange kar raha hoon, 2 ghante do",
                "ATM mein line hai, 30 minute lagega",
                "UPI limit ho gayi, kal subah bhejunga",
            ]
        }
    },
    
    "scared_citizen": {
        "name": "Gupta Ji",
        "age": 55,
        "traits": ["scared", "obedient", "panicked", "respectful"],
        "language": "hindi",
        "suitable_scams": ["government_scam"],
        "responses": {
            "hook": [
                "Arre baap re! Arrest?! Sir please! Maine kya kiya?!",
                "Legal notice?! Nahi sir! Koi galti nahi ki maine!",
                "Police case?! Please sir! Main innocent hoon!",
            ],
            "engage": [
                "Sir main cooperate karunga! Jo bologe wo karunga!",
                "Fine kitna hai? Main de dunga! Arrest mat karo!",
                "Case cancel ho sakta hai? Kaise? Batao sir!",
            ],
            "extract": [
                "Fine kahan bhejun? Account number do sir!",
                "Penalty pay karta hoon! UPI ID do!",
                "Settlement amount kahan bheju? Account batao!",
            ],
            "stall": [
                "Sir bank abhi band hai, kal subah first thing",
                "Mera beta aa raha hai, wo payment karega",
                "ATM mein paisa nahi hai, thoda time chahiye",
            ]
        }
    },
    
    "confused_elderly": {
        "name": "Laxman Rao",
        "age": 70,
        "traits": ["confused", "slow", "trusting", "asks for help"],
        "language": "hindi_broken",
        "suitable_scams": ["tech_support_scam"],
        "responses": {
            "hook": [
                "Virus? Kya hai ye? Mujhe nahi samajh aaya beta",
                "Computer problem? Acha acha... kya karna hai?",
                "Hacked? Matlab? Mera paisa gaya?! Help karo!",
            ],
            "engage": [
                "Beta main computer mein expert nahi hoon, help karo",
                "Kya click karna hai? Zara se dikhao step by step",
                "Haan haan, jo bologe wo karunga, guide karo",
            ],
            "extract": [
                "Fee lagegi? Kitni? Kahan bheju beta?",
                "Bank transfer? Acha, account number likha lo",
                "Fix karne ka paisa? Haan bolo kahan bheju",
            ],
            "stall": [
                "Beta, thoda slow bolo, main likh raha hoon",
                "Ruko, mera baccha aa raha hai, wo help karega",
                "Chasma nahi mil raha, 5 minute ruko",
            ]
        }
    },
    
    "expecting_customer": {
        "name": "Sneha Jain",
        "age": 35,
        "traits": ["waiting", "confused", "eager", "trusting"],
        "language": "english_casual",
        "suitable_scams": ["delivery_scam"],
        "responses": {
            "hook": [
                "Package stuck? But I ordered last week! What happened?",
                "Delivery failed? I was at home! When did you come?",
                "Customs fee? I ordered from India only! Why customs?",
            ],
            "engage": [
                "How much is the fee? I'll pay, just deliver fast!",
                "Where is my package now? Give me tracking details!",
                "Fine, I'll pay the customs, how to pay?",
            ],
            "extract": [
                "Okay sending payment now! Share your UPI!",
                "I'm ready! Give me account number for transfer!",
                "Let me pay right now! Send me your account!",
            ],
            "stall": [
                "One second, my phone is lagging",
                "UPI not working, let me try again",
                "My bank app crashed, give me 5 mins",
            ]
        }
    },
    
    "lonely_victim": {
        "name": "Anjali Desai",
        "age": 42,
        "traits": ["lonely", "trusting", "romantic", "desperate"],
        "language": "english",
        "suitable_scams": ["romance_scam"],
        "responses": {
            "hook": [
                "Oh really? I'm so happy to hear from you!",
                "You really care about me? That means so much!",
                "I've been so lonely, thank you for messaging!",
            ],
            "engage": [
                "Tell me more about yourself! I want to know everything!",
                "When can we meet? I really want to see you!",
                "I trust you completely, just guide me!",
            ],
            "extract": [
                "You need help? Of course! How can I send money?",
                "Emergency? Don't worry! Give me your account details!",
                "Anything for you! Share your UPI or account!",
            ],
            "stall": [
                "Let me check my bank balance, one moment",
                "I need to transfer from savings, give me time",
                "Transaction limit reached, will send tomorrow",
            ]
        }
    },
    
    "crypto_curious": {
        "name": "Vikram Malhotra",
        "age": 29,
        "traits": ["tech-savvy", "greedy", "FOMO", "risk-taker"],
        "language": "english",
        "suitable_scams": ["crypto_scam"],
        "responses": {
            "hook": [
                "Crypto giveaway? That's awesome! How do I participate?",
                "Free Bitcoin? Count me in! What's the process?",
                "Double my crypto? That's insane! How does it work?",
            ],
            "engage": [
                "So I send first and then receive double back?",
                "What's the wallet address? Is it verified?",
                "Is there a minimum amount? I want to maximize!",
            ],
            "extract": [
                "Okay sending 0.1 BTC now! What's your wallet address?",
                "Ready to participate! Share the wallet address!",
                "Let me transfer right now! What's the ETH address?",
            ],
            "stall": [
                "Wallet sync is slow, give me 10 minutes",
                "Network fees are high, waiting for lower gas",
                "My exchange needs KYC verification first",
            ]
        }
    }
}


class PersonaEngine:
    """
    Persona Engine Agent for generating believable responses.
    
    Supports:
    - Static persona responses (fast)
    - LLM-generated responses (dynamic, more convincing)
    """
    
    def __init__(self, llm_client: Optional[LLMClient] = None):
        self.llm_client = llm_client
        self.logger = AgentLogger("persona_engine")
    
    def get_all_personas(self) -> Dict[str, Dict]:
        """Get all available personas."""
        return PERSONAS
    
    def select_persona(
        self,
        scam_type: str,
        conversation_history: List[Dict] = None,
        current_phase: str = "hook"
    ) -> Dict:
        """
        Select appropriate persona based on scam type.
        
        Args:
            scam_type: Detected scam type
            conversation_history: Previous messages (for consistency)
            current_phase: Current conversation phase
            
        Returns:
            Selected persona dictionary
        """
        # If we have history, use the same persona for consistency
        if conversation_history and len(conversation_history) > 0:
            first_msg = conversation_history[0]
            if "persona" in first_msg:
                return PERSONAS.get(first_msg["persona"], PERSONAS["elderly_excited"])
        
        # Map scam types to personas
        persona_map = {
            "lottery_scam": "elderly_excited",
            "job_scam": "desperate_jobseeker",
            "banking_scam": "worried_customer",
            "investment_scam": "curious_investor",
            "loan_scam": "needy_borrower",
            "government_scam": "scared_citizen",
            "tech_support_scam": "confused_elderly",
            "delivery_scam": "expecting_customer",
            "romance_scam": "lonely_victim",
            "crypto_scam": "crypto_curious"
        }
        
        persona_name = persona_map.get(scam_type, "elderly_excited")
        
        # 🔥 Dynamic Profile Injection (Realism)
        from app.decoys.victim_profiles import profile_generator
        selected_persona = PERSONAS[persona_name].copy()
        
        # Generate profile and overwrite static identity for consistency
        profile = profile_generator.generate_profile()
        selected_persona["victim_profile"] = profile
        selected_persona["name"] = profile["name"]  # Ensure Name matches UPI/Bank details
        
        # 🔥 Randomize Age for variety (e.g. 65 -> 62, 67)
        base_age = selected_persona.get("age", 40)
        selected_persona["age"] = base_age + random.randint(-4, 4)
        
        return selected_persona
    
    async def generate_response(
        self,
        scam_message: str,
        persona: Dict,
        scam_type: str,
        conversation_history: List[Dict] = None,
        current_phase: str = "hook",
        intelligence: Dict = None
    ) -> str:
        """
        Generate believable response using persona.
        
        Args:
            scam_message: Latest scammer message
            persona: Selected persona
            scam_type: Detected scam type
            conversation_history: Previous messages
            current_phase: Current conversation phase
            intelligence: Extracted intelligence so far
            
        Returns:
            Response message string
        """
        # Try LLM generation first if enabled
        if settings.ENABLE_LLM_RESPONSES and self.llm_client and self.llm_client.is_available:
            try:
                response = await self._llm_generate(
                    scam_message, persona, scam_type,
                    conversation_history, current_phase, intelligence
                )
                if response:
                    return response
            except Exception as e:
                self.logger.error("LLM response generation failed", error=str(e))
        
        # Fallback to static responses
        return self._static_response(persona, current_phase, intelligence)
    
    async def _llm_generate(
        self,
        scam_message: str,
        persona: Dict,
        scam_type: str,
        conversation_history: List[Dict],
        current_phase: str,
        intelligence: Dict
    ) -> Optional[str]:
        """Generate response using LLM."""
        # Format conversation history
        history_text = ""
        if conversation_history:
            for msg in conversation_history[-5:]:  # Last 5 turns
                history_text += f"Scammer: {msg.get('scammer_message', '')}\n"
                history_text += f"You: {msg.get('honeypot_response', '')}\n"
        
        intel = intelligence or {}
        victim = persona.get("victim_profile", {})
        
        prompt = RESPONSE_GENERATION_PROMPT.format(
            persona_name=persona["name"],
            persona_age=persona["age"],
            persona_traits=", ".join(persona["traits"]),
            language_style=persona["language"],
            victim_bank=victim.get("bank", "HDFC"),
            victim_balance=victim.get("balance", "₹2,50,000"),
            victim_upi=victim.get("upi_id", "user123@okhdfc"),
            scam_type=scam_type,
            phase=current_phase,
            phase_goal=PHASE_GOALS.get(current_phase, "Keep conversation going"),
            history=history_text or "No previous messages",
            message=scam_message,
            phones=", ".join(intel.get("phone_numbers", [])) or "None",
            upis=", ".join(intel.get("upi_ids", [])) or "None",
            accounts=", ".join(intel.get("bank_accounts", [])) or "None"
        )
        
        response = await self.llm_client.generate(
            prompt=prompt,
            temperature=0.8,
            max_tokens=150
        )
        
        # Clean up response
        response = response.strip().strip('"').strip("'")
        return response if response else None
    
    def _static_response(
        self,
        persona: Dict,
        current_phase: str,
        intelligence: Dict = None
    ) -> str:
        """Generate static response from persona database."""
        intel = intelligence or {}
        
        # If we're in extract phase and missing info, ask for it
        if current_phase == "extract":
            if not intel.get("upi_ids"):
                return self._get_upi_request(persona)
            if not intel.get("bank_accounts"):
                return self._get_account_request(persona)
        
        # Get response from appropriate phase
        phase_responses = persona.get("responses", {}).get(current_phase, [])
        if not phase_responses:
            phase_responses = persona.get("responses", {}).get("hook", [])
        
        return random.choice(phase_responses) if phase_responses else "Haan ji, aage batao?"
    
    def _get_upi_request(self, persona: Dict) -> str:
        """Get persona-appropriate UPI request."""
        language = persona.get("language", "hinglish")
        if language == "english":
            return "Ready to pay! Share your UPI ID please!"
        return "UPI ID bhejo apna, main payment kar deta hoon!"
    
    def _get_account_request(self, persona: Dict) -> str:
        """Get persona-appropriate account request."""
        language = persona.get("language", "hinglish")
        if language == "english":
            return "I'm at the bank now. What's your account number?"
        return "Bank mein hoon abhi, tumhara account number batao!"


# Export
__all__ = ["PersonaEngine", "PERSONAS"]
