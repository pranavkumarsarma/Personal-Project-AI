# Strands Agents AI Project

This project demonstrates how to build AI agents using AWS Strands Agents, an open-source SDK that takes a model-driven approach to building and running AI agents.

## Overview

Strands Agents simplifies agent development by embracing the capabilities of state-of-the-art models to plan, chain thoughts, call tools, and reflect. With Strands, you can define a prompt and a list of tools to build an agent, then test it locally and deploy it to the cloud.

## Core Concepts

An agent in Strands consists of three components:
1. **Model**: Any model with reasoning/tool-use capabilities (Bedrock, Claude, Llama, etc.)
2. **Tools**: Functions the agent can call (MCP servers, custom Python functions, pre-built tools)
3. **Prompt**: Natural language instructions defining the agent's task

## Project Structure

```
.
├── README.md                 # This file
├── requirements.txt          # Python dependencies
├── .env.example             # Environment variables template
├── agents/                  # Agent implementations
│   ├── __init__.py
│   ├── naming_agent.py      # Example naming assistant
│   ├── code_assistant.py    # Code generation assistant
│   └── research_agent.py    # Research and analysis agent
├── tools/                   # Custom tools
│   ├── __init__.py
│   ├── file_tools.py        # File manipulation tools
│   ├── api_tools.py         # HTTP/API tools
│   └── aws_tools.py         # AWS service integration tools
├── config/                  # Configuration files
│   ├── __init__.py
│   ├── models.py            # Model configurations
│   └── settings.py          # Application settings
├── deployment/              # Deployment configurations
│   ├── lambda/              # AWS Lambda deployment
│   ├── fargate/             # AWS Fargate deployment
│   └── ec2/                 # EC2 deployment
├── examples/                # Example scripts
│   ├── basic_agent.py       # Simple agent example
│   ├── multi_agent.py       # Multi-agent collaboration
│   └── mcp_integration.py   # MCP server integration
├── tests/                   # Test files
│   ├── __init__.py
│   ├── test_agents.py
│   └── test_tools.py
└── scripts/                 # Utility scripts
    ├── setup.py             # Project setup
    └── deploy.py            # Deployment script
```

## Quick Start

1. **Install Dependencies**
   ```bash
   pip install -r requirements.txt
   ```

2. **Set Environment Variables**
   ```bash
   cp .env.example .env
   # Edit .env with your API keys and settings
   ```

3. **Run Basic Example**
   ```bash
   python examples/basic_agent.py
   ```

## Prerequisites

- Python 3.8+
- AWS Account (for Bedrock models)
- GitHub Token (for some tools)
- OpenAI API Key (optional, for OpenAI models)

## Environment Variables

- `AWS_REGION`: AWS region for Bedrock (default: us-west-2)
- `GITHUB_TOKEN`: GitHub personal access token
- `OPENAI_API_KEY`: OpenAI API key (if using OpenAI models)
- `ANTHROPIC_API_KEY`: Anthropic API key (if using Claude via Anthropic API)

## Agent Examples

### 1. Naming Agent
Helps generate names for projects with domain/GitHub availability checking.

### 2. Code Assistant
Generates and reviews code with access to documentation and APIs.

### 3. Research Agent
Performs research tasks with web search and document analysis capabilities.

## Deployment Options

1. **Local Development**: Run agents directly on your machine
2. **AWS Lambda**: Serverless deployment for event-driven agents
3. **AWS Fargate**: Container-based deployment for scalable agents
4. **AWS EC2**: Full control deployment for complex requirements

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests for new functionality
5. Submit a pull request

## Resources

- [Strands Agents Documentation](https://strandsagents.com/0.1.x/)
- [Strands Agents GitHub](https://github.com/strands-agents)
- [Model Context Protocol](https://modelcontextprotocol.io/)
- [AWS Bedrock Documentation](https://docs.aws.amazon.com/bedrock/)

## License

This project is licensed under the Apache License 2.0 - see the LICENSE file for details.
