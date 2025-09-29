import re
import os
import ast
import json
import textwrap
import typer
from typing import List, Tuple

class FileOperations:
    @staticmethod
    def load_reference_dir(dirpath):
        """
        Load reference code from all files in a directory.
        """
        reference_code = ''
        for file_name in os.listdir(dirpath):
            file_path = os.path.join(dirpath, file_name)
            if os.path.isfile(file_path):
                reference_code += f'*{file_name}*\n'
                reference_code += FileOperations.load_reference_code(file_path)
                reference_code += '\n'
        return reference_code

    @staticmethod
    def load_reference_code(file_path, load_python_functions=False):
        """
        Load reference code from a file.
        """
        _, file_extension = os.path.splitext(file_path)

        ext_map = {
            'py': 'python',
            'java': 'java',
            'js': 'javascript',
            'html': 'html',
            'css': 'css',
            'cpp': 'c++',
            'yaml': 'yaml',
            'json': 'json',
            'ipynb': 'ipynb'
        }

        file_name = os.path.basename(file_path)
        with open(file_path, "r", encoding="utf-8") as fin:
            file_content = fin.read()
        try:
            ext = ext_map[file_extension[1:]]
            if ext == 'ipynb':
                reference_code = FileOperations.load_notebook_code(file_content, load_python_functions)
            elif ext == 'python' and load_python_functions:
                reference_code = FileOperations.load_python_functions(file_content)
            else:
                reference_code = f'```{ext}\n{file_content}\n```'
        except KeyError:
            ext = 'unknown'

        reference_code = f'*{file_name}*\n' + reference_code
        return reference_code


    @staticmethod
    def load_python_functions(file_content):
        """
        Load specific functions or classes from a Python file.
        """
        # Parse the file content into an Abstract Syntax Tree (AST)
        module = ast.parse(file_content)
        # Extract all function definitions and class definitions from the AST
        functions = [node for node in module.body if isinstance(node, ast.FunctionDef)]
        classes = [node for node in module.body if isinstance(node, ast.ClassDef)]
        # Initialize a dictionary to map function names to their respective class names
        func_class_dict = {}
        # Also, map the function names to the class name in func_class_dict
        for class_ in classes:
            class_functions = [node for node in class_.body if isinstance(node, ast.FunctionDef)]
            functions.extend(class_functions)
            for func in class_functions:
                func_class_dict[func.name] = class_.name
        # Get the names of all functions and classes
        function_names = [func.name for func in functions]
        class_names = [class_.name for class_ in classes]
        # Print the names of all classes and functions for the user to select from
        typer.secho('\nLoading classes and functions from the module...\n', fg=typer.colors.WHITE, bold=True)
        typer.secho('Classes...', fg=typer.colors.GREEN, bold=True)
        for i, class_name in enumerate(class_names):
            typer.secho(f'{i + 1}. {class_name}', fg=typer.colors.WHITE)
        typer.secho('Functions...', fg=typer.colors.GREEN, bold=True)
        for i, func_name in enumerate(function_names, start=len(class_names) + 1):
            if func_name in func_class_dict:
                typer.secho(f'{i}. {func_name} ({func_class_dict[func_name]})', fg=typer.colors.WHITE)
            else:
                typer.secho(f'{i}. {func_name}', fg=typer.colors.WHITE)
        # Initialize a list to store the selected items
        selected_items = []
        # Keep asking the user for their choice until they enter a non-integer
        typer.secho('\nEnter the number of the function or class you want to load: ', fg=typer.colors.MAGENTA, bold=True)
        typer.secho('(Note: Enter key to exit) ', fg=typer.colors.MAGENTA, bold=True)
        while True:
            choice = input()
            if not choice.isdigit():
                break
            try:
                # If the choice is a valid integer, add the corresponding item to the selected_items list
                item_index = int(choice) - 1
                if item_index < len(classes):
                    selected_items.append(classes[item_index])
                else:
                    selected_items.append(functions[item_index - len(classes)])
            except (ValueError, IndexError):
                typer.secho('Invalid choice', fg=typer.colors.RED)
        # Print the number of items that will be loaded
        typer.secho(f'Loading {len(selected_items)} items...', fg=typer.colors.GREEN)
        # If no items were selected, return the entire file content
        if len(selected_items) == 0:
            reference_code = file_content
        else:
            # Otherwise, generate the reference code from the selected items
            reference_code = ''
            selected_items_grouped = {}
            # Group the selected items by their class
            for item in selected_items:
                if isinstance(item, ast.FunctionDef) and item.name in func_class_dict:
                    class_name = func_class_dict[item.name]
                    if class_name not in selected_items_grouped:
                        selected_items_grouped[class_name] = []
                    selected_items_grouped[class_name].append(item)
                else:
                    # If the item is not a function or its class was not selected, add it to the reference code directly
                    code_block = ast.unparse(item)
                    code_block = FileOperations.extract_comments(code_block, file_content)
                    reference_code += f'{code_block}\n'
            # For each class, add its definition and its functions to the reference code
            for class_name, items in selected_items_grouped.items():
                class_def = f'class {class_name}:\n'
                reference_code += class_def
                for item in items:
                    code_block = '\n'.join((f'\t{line}' for line in ast.unparse(item).split('\n')))
                    code_block = FileOperations.extract_comments(code_block, file_content)
                    reference_code += f'{code_block}\n\n'
        # Wrap the reference code in a Python code block
        reference_code = f'```python\n{reference_code}\n```'
        return reference_code
   
    @staticmethod
    def extract_comments(extracted_code, file_content):
        """
        Take code extracted from unparsed AST and insert comments from the original file.

        Args:
            extracted_code (str): The code extracted from the unparsed AST.
            file_content (str): The content of the original file.
        """
        # Strip all lines in the file content, and store in list
        file_lines = [line.strip() for line in file_content.split('\n')]
        ast_lines = extracted_code.split('\n')
        modified_ast_lines = []
        for line in ast_lines:
            if line.strip() in file_lines:
                line_index = file_lines.index(line.strip())
                # Check the lines immediately above for comments
                if line_index > 0 and file_lines[line_index - 1].startswith('#'):

                    # Extract the comment
                    comment = file_lines[line_index - 1]
                    # Get the whitespace at the beginning of the line
                    whitespace = line[:len(line) - len(line.lstrip())]
                    # Use textwrap.indent() to add the correct indentation to the comment
                    comment = textwrap.indent(comment, whitespace)
                    modified_ast_lines.append(comment)
                # Remove previous lines from file lines
                file_lines = file_lines[line_index + 1:]

            modified_ast_lines.append(line)
        # Return the modified unparsed AST with the comments inserted
        return '\n'.join(modified_ast_lines)

    @staticmethod
    def load_notebook_code(file_content, load_python_functions=False):
        """
        Load code blocks from a Jupyter Notebook.
        """
        notebook_content = json.loads(file_content)
        code_blocks = []
        for cell in notebook_content['cells']:
            if cell['cell_type'] == 'code':
                # Preprocess the code to remove or comment out any lines that start with a `%`.
                code = ''.join(cell['source'])
                code = re.sub(r'^%.*$', '#\g<0>', code, flags=re.MULTILINE)
                code_blocks.append(code)
            # No markdown cells for now.
            # elif cell['cell_type'] == 'markdown':
                # Include the content of markdown cells.
                # code_blocks.append(''.join(cell['source']))
        reference_code = '\n'.join(code_blocks)
        if load_python_functions:
            return FileOperations.load_python_functions(reference_code)
        return f'```python\n{reference_code}\n```'

    @staticmethod
    def export_code(chat_history, default_file_name):
        """
        Export the code from the conversation.
        """
        for chat in reversed(chat_history):
            code_block = CodeOperations.extract_code(chat.content)
            python_code = []
            for lang, code in code_block:
                if lang == 'python':
                    python_code.append(code)

            if len(python_code) > 0:
                code = '\n'.join(python_code)
                file_name = input('Enter file_name (leave blank to use default): ')
                if file_name == '':
                    file_name = default_file_name

                # check if file exists, if so, add incrementing number
                if os.path.isfile(file_name):
                    i = 1
                    while True:
                        file_name = f'{file_name[:-3]}_{i}.py'
                        if not os.path.isfile(file_name):
                            break
                        i += 1

                with open(file_name, "w", encoding="utf-8") as fout:
                    fout.write(code)
                    return

        print("No Python code block found in the chat history.")

    @staticmethod
    def read_user_message(file_path):
        """
        Read the latest user message from the README file.
        """
        print('Reading user message from chat history...')
        with open(file_path, "r", encoding="utf-8") as fin:
            lines = fin.readlines()
            user_message = []
            for line in lines:
                if line.startswith('### human'):
                    user_message = []
                elif line.startswith('### ai'):
                    break
                else:
                    user_message.append(line)

            if len (user_message) > 0:
                return ' '.join(user_message) 

        return None

    @staticmethod
    def write_memory(memory_buffer, file_path):
        """
        Output chat history to readme file.
        """
        #check if folder exists, if not, create it
        if not os.path.isdir('dev'):
            os.mkdir('dev')
        with open(file_path, "w", encoding="utf-8") as fout:
            fout.write('## Chat History\n')
            fout.write('### human\n') # Start empy human message for user to fill in
            for m in reversed(memory_buffer.load_memory_variables({})['chat_history']):
                fout.write(f'### {m.type}\n')
                fout.write(f'{m.content}\n')

    @staticmethod
    def write_user_message_draft(message: str, file_path: str):
        """
        Write a draft user message to the README file.
        Args:
            message (str): The message to be added.
            file_path (str): The path to the README file.
        """
        with open(file_path, "r+", encoding="utf-8") as f:
            lines = f.readlines()
            human_message_start_index = None
            human_message_end_index = None
            for i, line in enumerate(lines):
                # Start Index
                if line.startswith('### human'):
                    human_message_start_index = i
                # End Index
                elif human_message_start_index is not None and line.startswith('### ai'):
                    human_message_end_index = i
                    break
                        
            # if human message section exists, add file has content
            if human_message_start_index is not None and human_message_end_index is not None:
                lines.insert(human_message_end_index, message + '\n')
            # if human message section exists, but file is empty
            elif human_message_start_index is not None and human_message_end_index is None:
                lines.extend([message + '\n'])
            # If no human message section exists, create one and add the new message.
            else:
                lines.extend(['### human\n', message + '\n'])

            # Write the updated content back to the file.
            f.seek(0)
            f.writelines(lines)
            f.truncate()

class CodeOperations:
    @staticmethod    
    def extract_code(text: str) -> List[Tuple[str, str]]:
        code_pattern = re.compile(r"```(\w+)\n([\s\S]*?)\n```")
        code_blocks = code_pattern.findall(text)
        extracted = []
        for lang, code in code_blocks:
            extracted.append((lang.strip(), code.strip()))
        return extracted