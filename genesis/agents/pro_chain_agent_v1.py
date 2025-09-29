# Python Package Imports
from typing import Any, Dict, Optional, Tuple

# Project Imports
from agents.default_agent import DefaultAgent
from src.menu_functions import MenuFunctions

# 3rd party imports
from langchain.chat_models import ChatOpenAI
from langchain.prompts import (
    ChatPromptTemplate,
    SystemMessagePromptTemplate,
    MessagesPlaceholder,
    HumanMessagePromptTemplate,
    AIMessagePromptTemplate
)
from langchain.memory import ConversationBufferWindowMemory
from langchain.chains import LLMChain
from langchain.chains.base import Chain
from langchain.pydantic_v1 import BaseModel
from langchain.schema.messages import AIMessage, BaseMessage, HumanMessage



class ProChainAgentV1():
    """
    The `ProChainAgentV1` class is short for programmer chain, and is an experimental
    process for getting higher quality code from language models.
    
    It is a conversational agent that takes chat history and a human message and passes it through a chain of language models. 
    The output of the last language model is returned as the agent's response and saved to the agent's memory.

    NOTE: !!!!!!!!!!!!!!!!!
    NOTE: !!!!!!!!!!!!!!!!!
    NOTE: `ProChainAgentV1` is a sibling class of `DefaultAgent`, they should eventually share a common base class. To enforce
    common methods, we can use an abstract base class.
    NOTE: !!!!!!!!!!!!!!!!!
    NOTE: !!!!!!!!!!!!!!!!!
    """

    def __init__(self, agent_params, conversation, memory):
        """
        Initialize a new instance.

        NOTE: Unsure if we need to call super().__init__ here. As I don't want intermediate chain calls to be saved to memory.

        Args:
            model_params (dict): A dictionary containing the parameters for the AI agent.
            memory (ConversationBufferWindowMemory, optional): An instance of the ConversationBufferWindowMemory class. Defaults to None.

        """
        # More Standard Agent Params
        self.memory: ConversationBufferWindowMemory = memory
        self.params = agent_params

        # Custom ProChainAgentV1 Params
        self.reference_code = []

        # Custom Menu Functions
        self.menu_function_list = [
            'load_reference_code'
        ]

        # Example
        # function_list = [getattr(self.menu_functions, func) for func in dir(self.menu_functions) if not func.startswith("__")]

        self.conversation = conversation
        self.menu_function_list = [getattr(self, func) for func in dir(self) if func in self.menu_function_list]

    def load_reference_code(self, conversation):
        """
        User selects file and its content saved to agent.

        Args:
            conversation (Conversation): An instance of the Conversation class.

        Returns:
            None
        """
        try:
            # Load reference code 
            reference_code = MenuFunctions._load_reference_code(conversation)
            self.reference_code.append(reference_code)

        except Exception as e:
            print(e)

    def prompt_agent(self, human_message):
        """
        Prompt the chain with human message.

        Args:
            human_message (str): The user's message.

        Returns:
            str: The AI's response.
        """


        # Add human message to memory
        input_message = human_message
        self.memory.chat_memory.add_message(HumanMessage(content=input_message))

        # Build chain only memory 
        chain_memory = ConversationBufferWindowMemory(memory_key='chat_history', return_messages=True, k=self.params['k'])
        if len(self.memory.chat_memory.messages) > 0:
            # Load memory based on k
            for message in self.memory.chat_memory.messages[-self.params['k']:]:
                # print(f"Loading message: {message}")
                chain_memory.chat_memory.messages.append(message)

        for chain_params in self.params['agent_chain']:
            # Create a new instance of the ChatPromptTemplate class
            prompt = ChatPromptTemplate(messages=[
                SystemMessagePromptTemplate.from_template(chain_params['role']), 
                MessagesPlaceholder(variable_name='chat_history'),
                # HumanMessagePromptTemplate.from_template('{human_message}') redundant
            ])
            llm = ChatOpenAI(temperature=self.params['temperature'], model=self.params['model'])
            chain = LLMChain(llm=llm, prompt=prompt, verbose=True, memory=chain_memory)
            output = chain({"human_message": input_message})
            label = f'\n\nINTERMEIDAITE AI ASSISTANT STEP - AGENT: {chain_params["name"]}\n\n'
            input_message = output['text']
            # How might you modify `prompt_agent` to allow for more customization of prompts for differant instances in the chain?
            chain_memory.chat_memory.add_message(AIMessage(content=label + input_message))

        # Save the final output to memory
        self.memory.chat_memory.add_message(AIMessage(content=input_message))
        return input_message

