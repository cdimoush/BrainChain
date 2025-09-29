# Python Package Imports
import sys
import os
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
from langchain.vectorstores import Chroma
from langchain.embeddings import OpenAIEmbeddings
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


class RetrieverAgent(DefaultAgent):
    """
    Retriever agent is agent that connectors to vector database and retrieves information before
    responding to the user.
    """

    def __init__(self, agent_params, conversation, memory):
        """
        Initialize a new instance.
        """
        # Initialize DefaultAgent
        super().__init__(agent_params, conversation, memory)

        # Database connection
        # Note: Hard codding for now.

        # For directory, go one up from current directory, then into misc_documents/db_docs
        persist_directory = os.path.abspath(os.path.join(os.path.dirname(__file__), '../..', 'genesis_database', 'db_3blue_1brown'))
        
        embedding = OpenAIEmbeddings()
        self.db = Chroma(persist_directory=persist_directory,
                        embedding_function=embedding)
        
        # Retriever
        self.retriever = self.db.as_retriever()
        self.retriever = self.db.as_retriever(
            search_type="similarity_score_threshold", search_kwargs={"k": 2, "score_threshold": 0.2}
        )

        # Custom Menu Functions
        """ 
        Commented out for now, but this is what is needed to add custom menu functions to an agent.

        self.menu_function_list = [
            'load_reference_code'
        ]

        self.menu_function_list = [getattr(self, func) for func in dir(self) if func in self.menu_function_list]
        """

    def prompt_agent(self, human_message):
        """
        Prompt the chain with human message.

        Args:
            human_message (str): The user's message.

        Returns:
            str: The AI's response.
        """
        docs = self.retriever.get_relevant_documents(human_message)

        # DEBUG
        print(f"Retriever found {len(docs)} relevant documents.")


        database_results = "\n\nDATABASE RESULTS:\n"
        for doc in docs:
            database_results += f"Source: {doc.metadata['source']}\n"
            database_results += f"Content: {doc.page_content}\n\n"

        query = human_message + database_results


        return self.model({"human_message": query})['text']
