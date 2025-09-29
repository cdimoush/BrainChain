# Native imports 
import os
import yaml

# Local imports
from src.utils import FileOperations
from src.menu_functions import MenuFunctions

# 3rd party imports
from langchain.memory import ConversationBufferMemory
from langchain.chat_models import ChatOpenAI
from langchain.prompts import (
    ChatPromptTemplate,
    MessagesPlaceholder,
    SystemMessagePromptTemplate,
    HumanMessagePromptTemplate,
)
from langchain.chains import LLMChain
import typer

class Conversation:
    """ 
    The `Conversation` class is the main class for the chat room infrastructure of the `genesis` project. 
    It is responsible for managing the conversation between the user and the AI agent. 

    The class is initialized with a custom parameter file, which is used to overwrite the default parameters. 
    The parameters include reference directories and the default export path. 

    `conversation_loop` is the main loop for the conversation. 
    """

    def __init__(self, custom_param_file=None):
        """
        Initialize a new instance of the Conversation class.
        """
        self.agent = None
        self.agent_name = None
        self._backup_agent_params = None
        self.menu_functions = MenuFunctions()
        self.memory_cache = ConversationBufferMemory(memory_key='chat_history', return_messages=True)

        # Load default param file
        default_param_file = 'params/general_params/default_params.yaml'
        # Check if default param file exists
        if not os.path.exists(default_param_file):
            raise FileNotFoundError(f'Param file {default_param_file} does not exist...')
        with open(default_param_file, 'r') as file:
            params = yaml.safe_load(file)

        # Load custom param file
        if custom_param_file is not None:
            # Check if param file exists
            if not os.path.exists(custom_param_file):
                print(f'Warning: Param file {custom_param_file} does not exist... using default params instead...')
            else:
                print(f'Loading custom params from {custom_param_file}...')
                with open(custom_param_file, 'r') as file:
                    custom_params = yaml.safe_load(file)
                    # Update params with custom params (overwrites default params for matching keys, adds new keys if not present)
                    params.update(custom_params)

        # Instances from params
        self.chat_history_path = params['chat_history_path'] # Path to chat_history.md
        self.ref_dirs = params['reference_dirs'] # List of reference directories
        self.agent_param_files = params['agent_param_files'] # List of param file paths

    def conversation_loop(self, human_message=None):
        """
        Main loop for the conversation. Changes the agent if none is set, writes the agent's memory to a file, and then enters a loop where it displays the menu and waits for user input. The loop can be exited with a keyboard interrupt.

        Args:
            human_message (str, optional): Initial message from the human user. Defaults to None.
        """
        if self.agent is None:
            self.menu_functions.change_agent(self)

        FileOperations.write_memory(self.memory_cache, self.chat_history_path)
        try:
            while True:
                if self.menu():
                    continue
                else: # Kill chatbot
                    raise KeyboardInterrupt
        except KeyboardInterrupt:
            pass

        print('Exiting...')
    
    def prompt_agent(self):
        """
        Handles the user's message. Reads the user's message from a file, prints it, and then gets the AI's response. 
        The AI's response is printed and then saved to the memory cache. The memory cache is then written to a file.
        """
        human_message = FileOperations.read_user_message(self.chat_history_path)
        print(f"User: \n{human_message}")
        ai_message = self.agent.prompt_agent(human_message)
        # print(f"AI: \n{output}")
        # print(f"AI: \n{output['text']}")

        # print(self.agent.memory.chat_memory.messages)

        # Save agent memory to cache
        # agent_memory = self.agent.memory.chat_memory.messages
        # if len(agent_memory) > 1:
        #     self.memory_cache.chat_memory.messages.append(agent_memory[-2]) # Latest human message
        #     self.memory_cache.chat_memory.messages.append(agent_memory[-1]) # Latest AI message
        #     FileOperations.write_memory(self.memory_cache, self.chat_history_path)

        self.memory_cache.chat_memory.add_user_message(human_message)
        self.memory_cache.chat_memory.add_ai_message(ai_message)
        FileOperations.write_memory(self.memory_cache, self.chat_history_path)

        
    def menu(self):
        """
        Displays the menu options to the user and waits for their selection. 
        The user can choose to kill the chatbot, prompt the AI, select a menu option, or write a user message draft.
        """
        main_function_list = [getattr(self.menu_functions, func) for func in dir(self.menu_functions) if not func.startswith("__")]

        # Main Menu
        main_menu = ""
        idx = 1
        menu_options = {}
        # for key, func in menu_options.items():
        for func in main_function_list:
            # Check that function is not a private function
            if not func.__name__.startswith("_"):
                menu_options[str(idx)] = func
                main_menu += f"{idx}. {func.__name__}\n"
                idx += 1

        typer.secho("\n📖 Main Menu Functions:", fg=typer.colors.GREEN, bold=True)
        typer.secho(main_menu, fg=typer.colors.WHITE, bold=True)

        # Agent Menu
        # Test if agent has menu functions
        agent_menu = ""
        if hasattr(self.agent, 'menu_function_list'):
            for func in self.agent.menu_function_list:
                menu_options[str(idx)] = func
                agent_menu += f"{idx}. {func.__name__}\n"
                idx += 1

        if agent_menu != "":
            typer.secho("🤖 Agent Menu Functions: ", fg=typer.colors.GREEN, bold=True)
            typer.secho(agent_menu, fg=typer.colors.WHITE, bold=True)
                
        # Execution Commands
        cmd_menu = "⚡ Execution Commands:"
        cmd_menu += "\n(press ` to kill chatbot)"
        cmd_menu += "\n(press . to prompt llm)"

        typer.secho(cmd_menu, fg=typer.colors.RED, bold=True)

        input_hint = f"\n(Model: {self.agent_name}) Make selections or type prompt draft..."
        typer.secho(input_hint, fg=typer.colors.MAGENTA, bold=True)
        selection = input()
        if selection == '`':
            return False
        elif selection == '.':
            self.prompt_agent()
        elif selection in menu_options.keys():
            menu_options[selection](self)
        else:
            print(f'Writing user message draft: {selection}')
            FileOperations.write_user_message_draft(selection, self.chat_history_path)
        
        return True
