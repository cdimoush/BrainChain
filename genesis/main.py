import argparse
from src.conversation import Conversation

# Create the parser
parser = argparse.ArgumentParser(description='Select default or local parameters.')

# Add the arguments
parser.add_argument('ParamType', metavar='param_type', type=str, help='the type of parameters to use (default or local)', nargs='?', default='default')

# Execute the parse_args() method
args = parser.parse_args()

if args.ParamType.lower() == 'local':
    param_file = 'params/general_params/local_params.yaml'
else: # default
    param_file = 'params/general_params/default_params.yaml'

c = Conversation(custom_param_file=param_file)
c.conversation_loop()
