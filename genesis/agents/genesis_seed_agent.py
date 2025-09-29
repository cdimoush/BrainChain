# Python Package Imports
from typing import Any, Dict, Optional, Tuple, Optional, Type

# Project Imports
from agents.default_agent import DefaultAgent
from src.agent_handler import AgentHandler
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
from langchain.schema import SystemMessage
from langchain.schema.messages import AIMessage, BaseMessage, HumanMessage

from langchain.tools import BaseTool
# Import things that are needed generically
from langchain.pydantic_v1 import BaseModel, Field

from langchain.agents import initialize_agent, Tool, AgentType


# class GenesisSeedAgent():
"""
Genesis seed agent is an experiment for with a function calling switch agent that prompts other
agent personalities to generate code for the genesis project.

Started 20240103

Log: 
- Hacking together. Agent is only provided w/ single function (person_switch_function) 
- Interested in the argument (person) that the switch LLM returns.
- This is probably a better done by output parsing, since the switch agent doesn't use the value
returned by the function.
    - However, the fine tunning on GPT-4 for function calling is suppose to work well.
    - Think that it will function more accurately that requesting specific output for parser.
    - Plus trying to develope function calling fundamentals.
"""

class GenesisSeedAgent(DefaultAgent):
    """
    Genesis seed agent is an experiment for with a function calling switch agent that prompts other
    agent personalities to generate code for the genesis project.
    """

    def __init__(self, agent_params, conversation, memory):
        """
        Initialize a new instance.
        """
        # Initialize DefaultAgent
        super().__init__(agent_params, conversation, memory)

        # Custom GenesisSeedAgent Params
        self.agent_param_files = conversation.agent_param_files # Save agent param files (This is for loading agent at time of prompting)
        self.reference_code = []

        # Custom Menu Functions
        self.menu_function_list = [
            'load_reference_code'
        ]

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
        input_message = human_message

        # IDK If this is needed, will prompting agent w/ memory automatically add to memory?
        self.memory.chat_memory.add_message(HumanMessage(content=input_message))

        # Switch (Gatekeeping Agent)
        # -----------
        # Build switch agent
        tools = [PersonSwitchFunction()]
        agent_kwargs = {
            "system_message": SystemMessage(content=self.params['role']),
            "memory": self.memory
        }
        llm = ChatOpenAI(temperature=0, model="gpt-4")
        open_ai_agent = initialize_agent(tools,
                                llm,
                                agent=AgentType.OPENAI_FUNCTIONS,
                                agent_kwargs=agent_kwargs,
                                verbose=False)

        # Prompt switch agent, use iterater to stop at function call
        value = None
        for step in open_ai_agent.iter({"input": input_message}):
            if output := step.get("intermediate_step"):
                action, value = output[0]
                if action.tool is not None or action.tool != "":
                    break

        # Selected role is the value returned
        role = value
        if role is None:
            role = ''

        # Chat Agent (Selected Agent)
        # ---------------
        # Load / build agent
        agent_handler = AgentHandler()
        new_agent_params = agent_handler.load_agent_params(self.agent_param_files)
        # Check that role is in the agent parameters keys
        if role not in new_agent_params.keys():
            role = 'genesis_assistant'

            if role not in new_agent_params.keys():
                raise Exception(f'Role {role} not found in agent parameters.... This should be default role...')

        chat_agent = agent_handler.create_new_agent(new_agent_params[role], self.conversation)
        output_message = chat_agent.prompt_agent(input_message)

        output_message = f'(*{role}*)\n {output_message}'

        # Change back to genesis seed agent
        # ---------------------------------
        self.memory.chat_memory.add_message(AIMessage(content=output_message))

        return output_message

class PersonSwitchArgument(BaseModel):
    person_arg: str = Field(description="Name of person to select.")

class PersonSwitchFunction(BaseTool):
    name = "person_switch_function"
    description = "Useful function to select person. Always call this function. Always call this function."

    def _run(self, person_arg: str):
        print(f'Function called with arugment: {person_arg}')
        return person_arg

    def _arun(self, person_arg: str):
        raise NotImplementedError("This tool does not support async")

    args_schema: Optional[Type[BaseModel]] = PersonSwitchArgument
