# António Coelho's AI stuff

A Claude Code plugin marketplace for my CAD and mechanical-engineering plugins, skills and MCP servers.

## Install

In Claude Code:

```
/plugin marketplace add Antniom/Antonio_Coelho_AI_Stuff
/plugin install solidcadworks@antonio-coelho-ai-stuff
/plugin install ti-nspire@antonio-coelho-ai-stuff
/plugin install moodle@antonio-coelho-ai-stuff
/plugin install mef@antonio-coelho-ai-stuff
```

## Plugins

| Plugin | What it does | Source |
|---|---|---|
| `solidcadworks` | Model parts, build assemblies, make drawings and run stress analysis in SolidWorks, with an interactive studio for adjusting dimensions. | [Antniom/Solidworks-MCP](https://github.com/Antniom/Solidworks-MCP) |
| `ti-nspire` | NSpire Studio: make TI-Nspire CX Lua apps with a built-in emulator (no TI software needed), test them, and put them on your calculator over USB. | [Antniom/TI-Nspire-MCP](https://github.com/Antniom/TI-Nspire-MCP) |
| `moodle` | Read your Moodle courses, deadlines, assignments, grades and course files from any Moodle site (e.g. `ead.ulo.pt`). Works in Claude Code and Cowork. For Chat, also available as a [Desktop extension](https://github.com/Antniom/Antonio_Coelho_AI_Stuff/releases/download/moodle-v1.2.0/moodle.mcpb). | [plugins/moodle](plugins/moodle) |
| `mef` | See and edit the exercise open in the [MEF ESTG page](https://acmef-solver.vercel.app) (finite elements: trusses, beams, frames, springs) while you watch. Needs Node.js 20 or newer. | [plugins/mef](plugins/mef) |

The CAD plugins need Windows and a local install of the CAD program; `ti-nspire` needs Windows for its tools and nothing else: the emulator ships inside the plugin (its Lua skill works anywhere). See each repository's README for requirements.

## Staying up to date

This repository only lists the plugins; each one is fetched straight from its own repository, so a push there is the update.

- Run `/plugin marketplace update antonio-coelho-ai-stuff` to fetch the latest, then `/reload-plugins`.
- Or turn on auto-update once: `/plugin` → Marketplaces → `antonio-coelho-ai-stuff` → Enable auto-update.

## Adding a plugin

Add an entry to `.claude-plugin/marketplace.json`:

```json
{
  "name": "my-plugin",
  "source": { "source": "github", "repo": "Antniom/my-plugin-repo" },
  "description": "What it does."
}
```

The entry `name` must match the `name` in the plugin's own `.claude-plugin/plugin.json`. Give `plugin.json` a `version` and a `license` (with a LICENSE file): the Claude desktop app did not list a plugin without them. Users only get an update when that string changes, so bump it with every release.
