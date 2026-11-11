# import: third-party libraries
from services.chatbot import ChatSession
from services.chatbot import USER_ROLE
from services.chatbot import ASSISTANT_ROLE


if __name__== "__main__":
    session = ChatSession()
    session.set_system_prompt("Explain concisely and clearly, without using technical jargon")
    while True:
        question = input("YOUR QUESTION \n")
        session.add_message(USER_ROLE, question)
        # anwser = session.chat()
        anwser = session.stream()
        session.add_message(ASSISTANT_ROLE, anwser)
        #print(f"AI ANSWER \n{anwser}")
