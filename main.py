import sys
from core.orchestrator import orchestrator
from core.database import init_db
from skills.maps_scraper import MapsScraperSkill
from skills.linkedin_apply import LinkedInApplySkill

def main():
    # Initialize Database
    init_db()

    # Register Skills
    orchestrator.register_skill("maps_scraper", MapsScraperSkill())
    orchestrator.register_skill("linkedin_apply", LinkedInApplySkill())

    # Get User Command
    if len(sys.argv) < 2:
        print("Usage: python main.py \"<natural language command>\"")
        sys.exit(1)

    user_command = sys.argv[1]
    print(f"Agent received command: {user_command}")
    
    # Execute
    result = orchestrator.route_request(user_command)
    print("Execution complete.")

if __name__ == "__main__":
    main()
