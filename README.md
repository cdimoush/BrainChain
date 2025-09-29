# BrainChain

BrainChain is an AI agent automation platform that provides conversation management, intelligent agents, and memory-enabled AI interactions. The project focuses on creating sophisticated AI systems with persistent memory, multi-agent coordination, and flexible conversation frameworks.

## 🚀 Features

### Genesis Framework
- **Conversation Management**: Advanced conversation loop with configurable parameters
- **Agent System**: Modular agent architecture with specialized roles
- **Memory Management**: Persistent conversation memory and context handling
- **Parameter Configuration**: Flexible YAML-based configuration system

### Enhanced AutoGen Agents
- **Memory-Enabled Agents**: Agents with short-term and long-term memory capabilities
- **Iterative Coding**: AI agents that can write, review, and improve code iteratively
- **Multi-Agent Coordination**: Support for complex multi-agent workflows

## 📁 Project Structure

```
BrainChain/
├── genesis/                    # Core conversation framework
│   ├── agents/                # AI agent implementations
│   ├── src/                   # Core source code
│   ├── params/                # Configuration files
│   └── main.py               # Entry point
├── genesis_database/          # Database components
├── __rip_off__/              # Third-party ideas to explore
│   └── andy_ai/              # Enhanced AutoGen implementations
└── README.md
```

## ⚙️ Configuration

The system uses YAML configuration files located in `genesis/params/`:
- `default_params.yaml`: Default system parameters
- `local_params.yaml`: Local overrides (gitignored)

## 🚀 Usage

### Basic Conversation
```bash
cd genesis
python main.py default  # Use default parameters
python main.py local    # Use local parameters
```

## 🧠 Core Components

### Genesis Framework
- **Conversation Class**: Main conversation management
- **Agent System**: Modular AI agents with specialized capabilities
- **Memory Management**: Persistent context and conversation history
- **File Operations**: Utilities for file handling and data management

### Enhanced AutoGen Components
- **MemoryEnabledAgent**: Agent with dynamic memory management
- **Iterative Coding**: Multi-agent code generation and review system
- **Memory Manager**: Handles short-term and long-term memory compression

## 🔧 Development

### Adding New Agents
1. Create agent class in `genesis/agents/`
2. Implement required interfaces
3. Add configuration to params files

### Memory Management
The system implements a three-tier memory system:
- **Chat Context (CC)**: Current conversation window
- **Short-Term Memory (STM)**: Recently compressed conversations
- **Long-Term Memory (LTM)**: Persistent agent knowledge

## 📚 Examples

### Basic Agent Interaction
```python
from genesis.src.conversation import Conversation

# Initialize conversation system
conv = Conversation(custom_param_file='params/default_params.yaml')
conv.conversation_loop()
```

### Memory-Enabled Agent Usage
```python
# Agent with memory capabilities
agent = MemoryEnabledAgent(
    name="research_assistant",
    gpt_config=your_config
)
# Agent automatically manages memory compression and retrieval
```