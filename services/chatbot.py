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

    def add_message(self, role, text):
        self.messages.append(
            {
                "role": role,
                "content": text
            }
        )

    def set_system_prompt(self, text):
        self.system = text

    def chat(self):
        param = {
            "model": _MODEL,
            "max_tokens": 10000,
            "messages": self.messages
        }

        if self.system:
            param["system"] = self.system
        
        try:
            awnser = self.client.messages.create(**param)
        except anthropic.AuthenticationError:
            print ("Khoa khong hop le")
            return None
        else:
            for item in awnser.content:
                if item.type == "text":
                    return item.text

    def stream(self):
        param = {
            "model": _MODEL,
            "max_tokens": 10000,
            "messages": self.messages
        }
        if self.system:
            param["system"] = self.system
        
        # with self.client.messages.stream(**param) as stream:
        #     for text in stream.text_stream:
        #         print (text, end="")

        param["stream"] = True
        
        stream = self.client.messages.create(**param)
        final_text = ""
        for event in stream:
            if(event.type == "message_start"):
                print("\n-------------AI bat dau tra loi-------------\n")
            if(event.type == "content_block_delta" and event.delta.type == "text_delta"):
                print(event.delta.text, end="")
                final_text += event.delta.text
            if(event.type == "message_stop"):
                print("\n\n-----------------AI da tra loi xong-----------------\n")
        return final_text

    
           
        
        

        




