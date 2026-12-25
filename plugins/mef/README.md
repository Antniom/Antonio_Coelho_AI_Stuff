# MEF ESTG

Connects Claude to the [MEF ESTG page](https://acmef-solver.vercel.app) open in your browser. Claude sees the exercise, puts problem statements on the drawing, edits nodes, bars, loads and supports, and reads the solution, while you watch. Everything it changes can be undone.

## Install

In a terminal (needs [Node.js](https://nodejs.org) 20 or newer):

```
claude plugin install mef --marketplace Antniom/Antonio_Coelho_AI_Stuff
```

Restart Claude Code if it was already open, then ask it, for example, "open MEF and put this problem on it". It opens a page that is already connected. To use a page you have open, ask for the link and paste it under **Ligar assistente**.

The first time, Chrome and Edge ask to access the local network: choose Allow.

## Another app that supports MCP

Clone this repository and add the server to the MCP settings of the app:

```json
{
  "mcpServers": {
    "mef": {
      "command": "node",
      "args": ["<folder of this repository>/plugins/mef/server/index.mjs"]
    }
  }
}
```

## How it connects

The server runs on your computer and listens only on `127.0.0.1`. It accepts only the MEF page, with the one-time code of the link. `MEF_SITE` points it at another address of the page, such as a local copy.
