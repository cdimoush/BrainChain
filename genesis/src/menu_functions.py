# Native imports 
import os
import yaml

# Local imports
from src.utils import FileOperations
from src.agent_handler import AgentHandler

# 3rd party imports
from langchain.memory import ConversationBufferMemory, ConversationBufferWindowMemory
from langchain.chat_models import ChatOpenAI
from langchain.prompts import (
    ChatPromptTemplate,
    MessagesPlaceholder,
    SystemMessagePromptTemplate,
    HumanMessagePromptTemplate,
)
from langchain.chains import LLMChain
import typer

class MenuFunctions:
    def add_reference_code_to_prompt(self, conversation):
        """
        User selects file and its content is written as a user message draft.

        Args:
            conversation (Conversation): An instance of the Conversation class.

        Returns:
            None
        """
        try:
            # Load reference code 
            reference_code = self._load_reference_code(conversation)

            # Write the loaded reference code as a user message draft
            FileOperations.write_user_message_draft(reference_code, conversation.chat_history_path)

        except Exception as e:
            print(e)
            
    def clear_chat_history(self, conversation):
        """
        This function clears the chat history stored by the agent. History remains in the chat_history.md file.
        
        NOTE: 
        
        Original strategy was just to assign a fresh instance of ConversationBufferMemory to the agent's memory attribute.

        This proved to be a problem in agents using LLMCahin, as the memory attribute is used to store the conversation history
        seems to be a seperate instance of ConversationBufferMemory.

        Could build better agent class, but for now lets just start with a new instance of agent.
        
        END NOTE
        """
        print('\nClearing chat history...')

        # old strategy
        # ------------
        # conversation.agent.memory = ConversationBufferMemory(memory_key="chat_history", return_messages=True)


        # new strategy
        # ------------
        agent_handler = AgentHandler()
        print('WTF WTF WTF')
        conversation.agent = agent_handler.create_new_agent(conversation._backup_agent_params, conversation, load_memory=False)



    def change_agent(self, conversation):
        """
        This method is used to change the AI agent in the conversation. It first loads the agent parameters from a YAML file.
        It then displays a list of available agents to the user and waits for their selection. The selected agent is then used
        to create a new agent which is set as the current agent in the conversation.

        Args:
            conversation (Conversation): The conversation instance where the agent needs to be changed.
        """
        # Create an instance of the AgentHandler class
        agent_handler = AgentHandler()

        # Load the agent parameters from the YAML file
        agent_params = agent_handler.load_agent_params(conversation.agent_param_files)

        # Initialize an empty list to store the agents
        agents = []

        selection_menu = ''
        # Enumerate over the keys in the agent parameters
        for (i, keys) in enumerate(agent_params.keys()):
            # Print the agent number and name
            selection_menu += f'{i + 1}. {keys}\n'

            # Append the agent parameters to the agents list
            agents.append(agent_params[keys])

        # Ask the user to select a agent
        typer.secho('\n🤖 Agent List: ', fg=typer.colors.GREEN, bold=True)
        typer.secho(selection_menu, fg=typer.colors.WHITE, bold=True)
        agent = MenuFunctions._get_user_input('Select Agent: ')

        if agent is not None:
            if agent.isdigit():
                agent = int(agent)
            else:
                agent = None

        if agent is None and conversation.agent_name is None:
            agent = 0
        elif agent is None:
            return

        # Set the agent name in the conversation to the selected agent name
        conversation.agent_name = list(agent_params.keys())[agent - 1]

        # Get the selected agent parameters
        agent_params = agents[agent - 1]

        # Save params as backup
        conversation._backup_agent_params = agent_params

        # Create a new agent with the selected agent parameters and set it as the current agent in the conversation
        agent_handler.change_conversation_agent(agent_params, conversation)

    @staticmethod
    def _get_user_input(prompt):
        """
        Get user input with error handling and option to go back.

        prompt: (str) The prompt to display to the user.

        return: (str) The user's input, or None if the user entered '`'.
        """
        typer.secho(prompt, fg=typer.colors.MAGENTA, bold=True)
        user_input = input('')
        if user_input == '`':
            print("Going back...")
            return None
        else:
            return user_input
        
    @staticmethod
    def _load_reference_code(conversation):
        """
        This function loads reference code from a specified directory. It first checks if the directory exists, 
        then lists all the files in the directory. The user is then prompted to select a file to load by entering 
        the corresponding number or typing in a file path. The selected file is then loaded and returned as a string.

        Args:
            conversation (Conversation): An instance of the Conversation class.

        Returns:
            None
        """
        dirpath = conversation.ref_dirs
        if not isinstance(dirpath, list):
            dirpath = [dirpath]

        # Check if each directory in the path exists, if not, remove it from the path
        for (i, dir) in enumerate(dirpath):
            if not os.path.isdir(dir):
                print(f"Directory '{dir}' does not exist.")
                dirpath.pop(i)

        # If no directories are found, print a message and return
        if len(dirpath) == 0:
            print('No directories found.')
            return

        # Initialize an empty list to store file paths
        file_list = []

        # For each directory in the path, list all files and add their paths to the file_list
        file_menu = ''
        for (i, dir) in enumerate(dirpath):
            files = os.listdir(dir)
            for (j, file) in enumerate(files):
                idx = len(file_list)
                file_menu += f'{idx + 1}. {file}\n'
                file_list.append(os.path.join(dir, file))

        # Print the file menu
        typer.secho('\n📄 File List: ', fg=typer.colors.GREEN, bold=True)
        typer.secho(file_menu, fg=typer.colors.WHITE, bold=True)

        # Prompt the user to enter a file number or a file path
        user_input = MenuFunctions._get_user_input('Enter the number of the file you want to load or type in a file path: ')

        # If no input is provided, return
        if user_input is None:
            return

        # Check if the input is an integer (file number)
        if user_input.isdigit():
            file_number = int(user_input)
            # If the file number is not valid, print a message and return
            if file_number > len(file_list) or file_number < 1:
                print('Invalid file number')
                return
            # Get the file path from the file_list using the file number
            filepath = file_list[file_number - 1]
        else:
            # If the input is not an integer, treat it as a file path
            filepath = user_input
            # If the file path is not valid, print a message and return
            if not os.path.isfile(filepath):
                print('Invalid file path')
                return

        # Load the reference code from the selected file
        return FileOperations.load_reference_code(filepath, load_python_functions=True)
