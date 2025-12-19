import ollama
from pathlib import Path
from config import settings

class LLMEngine:
    def __init__(self):
        self.reasoning_model = settings.MODEL_REASONING
        self.vision_model = settings.MODEL_VISION
        self.base_url = settings.OLLAMA_BASE_URL

    def ask_qwen(self, prompt: str, system_prompt: str = None) -> str:
        """
        Queries the Qwen model for reasoning.
        """
        messages = []
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        
        messages.append({"role": "user", "content": prompt})
        
        try:
            response = ollama.chat(model=self.reasoning_model, messages=messages)
            return response['message']['content']
        except Exception as e:
            print(f"Error querying Qwen: {e}")
            return ""

    def ask_moondream(self, image_path: str, prompt: str) -> str:
        """
        Queries the Moondream model for image analysis.
        """
        try:
            # Ensure path is a Path object or string
            path_obj = Path(image_path)
            if not path_obj.exists():
                return "Error: Image file not found."

            res = ollama.chat(
                model=self.vision_model,
                messages=[
                    {
                        'role': 'user',
                        'content': prompt,
                        'images': [str(path_obj)]
                    }
                ]
            )
            return res['message']['content']
        except Exception as e:
            print(f"Error querying Moondream: {e}")
            return ""

# Singleton instance
llm = LLMEngine()
