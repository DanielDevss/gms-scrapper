from ollama import Client

class Assistant:
    def __init__ (self, model: str = "gemma3:12b-cloud"):
        self.__model = model
        self.__client = Client(
            host="https://ollama.com",
            headers={'Authorization': 'Bearer bd5fcaf59e51428eb306246388f04e45.UCkEaZiq4z76O1CdJjBW9vUy'}
        )

    def ask (self, prompt: str, context: str) -> str:
        messages = []
        messages.append({
            "role": "system",
            "content" : f"Use la siguiente información como contexto para responder. Solo puedes responder sobre esta información, no puedes responder nada externo:\n\n{context}"
        })
        messages.append({
            "role": "user",
            "content": prompt
        })
        response = self.__client.chat(self.__model, messages=messages)
        return response.message.content
