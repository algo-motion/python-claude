"""Main chatbot program using the Anthropic API"""

# import: third-party libraries
from dotenv import load_dotenv
import anthropic
import json


# Constants
_MODEL = "claude-sonnet-5-5"
USER_ROLE = "user"
ASSISTANT_ROLE = "assistant"


# Classes and functions

class ChatSession:

    def __init__(self):
        self.messages = []
        load_dotenv()
        self.client = anthropic.Anthropic()
        self.system = None
        self.stop_sequences = None
        self.param = {
            "model": _MODEL,
            "max_tokens": 10000,
            "messages": self.messages
        } 

    def add_message(self, role, text):
        self.messages.append(
            {
                "role": role,
                "content": text
            }
        )

    def set_system_prompt(self, text):
        self.system = text
        if self.system:
            self.param["system"] = self.system

    def chat(self):
        try:
            anwser = self.client.messages.create(**self.param)
        except anthropic.AuthenticationError:
            print("Invalid API key")
            return None
        else:
            for item in anwser.content:
                if item.type == "text":
                    return item.text

    def stream(self):
        # with self.client.messages.stream(**param) as stream:
        #     for text in stream.text_stream:
        #         print (text, end="")

        self.param["stream"] = True
        
        stream = self.client.messages.create(**self.param)
        final_text = ""
        for event in stream:
            if event.type == "message_start":
                print("\n-------------AI is answering-------------\n")
            if event.type == "content_block_delta" and event.delta.type == "text_delta":
                print(event.delta.text, end="")
                final_text += event.delta.text
            if event.type == "message_stop":
                print("\n\n-----------------AI finished answering-----------------\n")
        return final_text

    
           
        
        

        




