# Meeting Notes MCP Server

An MCP server that gives AI apps tools, resources and prompts over a team's meeting summaries.

## Features

- Tools: `today`, `list_meetings`, `search_notes` and `open_action_items`
- Resources: `meetings://index` and `meetings://summary/{name}`
- Prompt: `weekly_update`, for one person's open action items

## Installation

You need [uv](https://docs.astral.sh/uv/) and [Git](https://git-scm.com/).

```shell
git clone https://github.com/YOUR-USERNAME/mcp-server.git
cd mcp-server
uv sync
```

## Usage

Open the folder in VS Code, and GitHub Copilot's chat starts the server from `.mcp.json`.
To try it in the MCP Inspector, which needs [Node.js](https://nodejs.org/):

```shell
npx @modelcontextprotocol/inspector uv run server.py
```

Built with Python and the [MCP Python SDK](https://github.com/modelcontextprotocol/python-sdk).
