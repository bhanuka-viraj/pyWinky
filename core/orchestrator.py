from core.llm import llm
import json

class Orchestrator:
    def __init__(self):
        self.skills = {}

    def register_skill(self, name: str, skill_instance):
        self.skills[name] = skill_instance

    def route_request(self, user_command: str):
        """
        Uses Qwen to decide which skill to invoke.
        """
        available_skills = list(self.skills.keys())
        prompt = (
            f"You are an orchestrator. The user wants to: '{user_command}'.\n"
            f"Available skills: {available_skills}.\n"
            "Return a JSON object with 'skill' (one of the available skills or None) "
            "and 'args' (a dictionary of arguments extracted from the command).\n"
            "Example: {\"skill\": \"maps_scraper\", \"args\": {\"search_term\": \"cafes\", \"location\": \"New York\", \"count\": 20}}"
        )

        response = llm.ask_qwen(prompt, system_prompt="You are a strict JSON responding agent.")
        
        # Clean response to ensure only JSON is parsed (sometimes LLMs add markdown)
        try:
            # Strip markdown code blocks if present
            clean_response = response.strip()
            if clean_response.startswith("```json"):
                clean_response = clean_response[7:]
            if clean_response.endswith("```"):
                clean_response = clean_response[:-3]
            
            plan = json.loads(clean_response)
            skill_name = plan.get("skill")
            args = plan.get("args", {})
            
            if skill_name in self.skills:
                print(f"Orchestrator: Routing to {skill_name} with args {args}")
                return self.skills[skill_name].execute(**args)
            else:
                return f"No suitable skill found for: {user_command}"
        except json.JSONDecodeError:
            print(f"Failed to parse Orchestrator response: {response}")
            return "Error parsing intent."

# Global orchestrator instance
orchestrator = Orchestrator()
