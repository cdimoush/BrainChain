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

class DefaultAgent():
    """
    The `DefaultAgent` class is a child class of `LLMChain` and represents the default AI agent in the `genesis` project.
    It is created by the `AgentHandler` class and includes a `prompt_llm` method to handle the user's message.
    """

    def __init__(self, agent_params, conversation, memory):
        """
        Initialize a new instance of the DefaultAgent class.

        Args:
            agent_params (dict): A dictionary containing the parameters for the AI agent.
            memory (ConversationBufferWindowMemory, optional): An instance of the ConversationBufferWindowMemory class. Defaults to None.
        """
        # Create a new instance of the ChatOpenAI class
        llm = ChatOpenAI(temperature=agent_params['temperature'], model=agent_params['model'])
        
        # Create a new instance of the ChatPromptTemplate class
        prompt = ChatPromptTemplate(messages=[
            SystemMessagePromptTemplate.from_template(agent_params['role']), 
            MessagesPlaceholder(variable_name='chat_history'), 
            HumanMessagePromptTemplate.from_template('{human_message}')
        ])

        self.conversation = conversation
        self.memory = memory
        self.model = LLMChain(llm=llm, prompt=prompt, verbose=False, memory=memory)

        # Save agent params
        self.params = agent_params

    def prompt_agent(self, human_message):
        """
        Simple prompting of agent with human message.

        Args:
            human_message (str): The user's message.

        Returns:
            str: The AI's response.
        """
        return self.model({"human_message": human_message})['text']
