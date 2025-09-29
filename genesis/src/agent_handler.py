# Native imports 
import os
import yaml
import importlib
from typing import Union, List

# Local imports
from agents.default_agent import DefaultAgent

# 3rd party imports
from langchain.chat_models import ChatOpenAI
from langchain.prompts import (
    ChatPromptTemplate,
    SystemMessagePromptTemplate,
    MessagesPlaceholder,
    HumanMessagePromptTemplate,
)
from langchain.memory import ConversationBufferWindowMemory
from langchain.chains import LLMChain

class AgentHandler:
    """
    The `AgentHandler` class is responsible for handling the AI agent in the `genesis` project. 
    It provides functionalities to load agent parameters from a file and to create a new agent.

    The `load_agent_params` method loads the parameters for the AI agent from a YAML file.

    The `create_agent` method creates a new AI agent with the loaded parameters. 
    It also loads the memory from the previous conversation if it exists.
    """

    def __init__(self):
        """
        Initialize a new instance of the AgentHandler class.
        """
        pass

    def load_agent_params(self, agent_params_path: Union[str, List[str]]) -> dict:
        """
        Load the parameters for the AI agent from a YAML file.

        Args:
            agent_params_path (list or str): The path(s) to the YAML file containing the parameters for the AI agent.

        Returns:
            dict: A dictionary containing the parameters for the AI agent.
        """
        # Initialize an empty dictionary to store the parameters
        agent_params = {}

        # If the input is a string, convert it to a list
        if isinstance(agent_params_path, str):
            agent_params_path = [agent_params_path]

        # Load the parameters from each file
        for file in agent_params_path:
            # Check if the parameter file exists
            if not os.path.exists(file):
                raise FileNotFoundError(f'Param file {file} does not exist...')
            
            # Load the parameters from the file
            with open(file, 'r') as f:
                params = yaml.safe_load(f)
            
            # Update the agent parameters with the parameters from the current file
            agent_params.update(params)

        return agent_params
    
    def create_new_agent(self, agent_params, conversation=None, load_memory=True):
        """
        Create a new AI agent with the loaded parameters. 
        Also load the memory from the previous conversation if it exists.

        Args:
            model (dict): A dictionary containing the parameters for the AI agent.
            conversation (Conversation): An instance of the Conversation class.

        Returns:
            LLMChain: An instance of the LLMChain class representing the AI agent.
        """
        # Create a new instance of the ConversationBufferWindowMemory class
        memory = ConversationBufferWindowMemory(memory_key='chat_history', return_messages=True, k=agent_params['k'])
        
        # Load memory from the previous conversation if it exists
        if load_memory and conversation is not None and conversation.agent is not None:
            # agent_cache = conversation.agent.memory.chat_memory.messages
            # agent_cache = conversation.
            if len(conversation.memory_cache.chat_memory.messages) > 0:
                # Load memory based on k
                for message in conversation.memory_cache.chat_memory.messages[-agent_params['k']:]:
                    # print(f"Loading message: {message}")
                    memory.chat_memory.messages.append(message)

        # If custom agent is specified, load it
        if 'custom_agent' in agent_params and agent_params['custom_agent']:
            try:
                print(f"importing module: {agent_params['custom_agent']['module']}")
                agent_module = agent_params['custom_agent']['module'].replace('/', '.')
                module = importlib.import_module(agent_module)
                class_ = getattr(module,  agent_params['custom_agent']['class'])
                new_agent = class_(agent_params, conversation, memory)
            except (ImportError, AttributeError, TypeError):
                print(f"Error occurred while loading custom agent. Loading default agent instead.")
                print(f"Error: {ImportError}")
                print(f"Error: {AttributeError}")
                print(f"Error: {TypeError}")
                new_agent = DefaultAgent(agent_params, conversation, memory)

        # Else load the DefaultAgent class
        else:
            new_agent = DefaultAgent(agent_params, conversation, memory)

        return new_agent
        
    def change_conversation_agent(self, agent_params, conversation):
        """
        Create a new AI agent. Update the conversation's agent with the new agent.
        Args:
            model (dict): A dictionary containing the parameters for the AI agent.
            conversation (Conversation): An instance of the Conversation class.

        Returns:
            LLMChain: An instance of the LLMChain class representing the AI agent.
        """
        conversation.agent = self.create_new_agent(agent_params, conversation)
    
