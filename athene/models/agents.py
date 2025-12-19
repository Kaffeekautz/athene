from enum import Enum
import os
import openai
from athene.models.static import personality_prompt
from athene.config import Config

APIKEY = Config.OPENAI_API_KEY
DEFAULT_MODEL = Config.MODEL
DEFAULT_TEMP = float(Config.TEMPERATURE)
messages = []

# Define the enum for Agent Modes with correct usage of Enum
class Agent_Mode(Enum):
    boolean = "boolean"
    selection = "selection"
    multi = "multi"
    string = "string"
    json = "json"
    integer = "integer"

class LLM_Models(Enum):
    gpt35 = "gpt-3.5-turbo-16k-0613"
    gpt40 = "gpt-4-turbo"

# Define the Agent class
class Agent:
    def __init__(
            self,
            prompt,
            mode,
            model=DEFAULT_MODEL,
            temperature=DEFAULT_TEMP,
            work_function=None):
        self.prompt = prompt
        self.model = model
        self.temperature = temperature
        self.work_function = work_function
        if isinstance(mode, Agent_Mode):
            self.mode = mode
        else:
            raise ValueError("Mode must be an instance of Agent_Mode")
    
    def work(self, input_text, **args):
        if self.work_function:
            return self.work_function(input_text, **args)
        else:
            return self.query(input_text)

    def query(self, input_text):
        global messages
        if len(messages) > 10:
            messages = [
                {"role": "system", "content": self.prompt},
                messages[len(messages) - 2],
                messages[len(messages) - 1],
            ]
        else:
            messages = [
                {"role": "system", "content": self.prompt},
            ]
        messages.append({"role": "user", "content": input_text})
        response = openai.chat.completions.create(
            model=self.model,
            temperature=self.temperature,
            messages=messages,
            stream=False
        )
        result = response.choices[0].message.content
        #print(f"Question: {input_text}, Answer: {result}")
        messages.append({"role": "assistant", "content": result})
        return result


# Creating an instance of Agent with a string mode, ensuring it's using the Enum
baseagent = Agent(personality_prompt, Agent_Mode.string)