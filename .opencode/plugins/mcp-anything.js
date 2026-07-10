/**
 * MCP-Anything plugin for OpenCode
 *
 * Registers the mcp-anything skill so agents can generate MCP servers
 * for any software on demand.
 *
 * Install: add to opencode.jsonc plugin array:
 *   "mcp-anything@git+https://github.com/Zaymadkid/mcp-anything.git"
 */

import path from 'path';
import fs from 'fs';
import { fileURLToPath } from 'url';

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const skillsDir = path.resolve(__dirname, '../../skills');

export const McpAnythingPlugin = async ({ client, directory }) => {
  return {
    // Register the skills directory so OpenCode discovers mcp-anything skill
    config: async (config) => {
      config.skills = config.skills || {};
      config.skills.paths = config.skills.paths || [];
      if (!config.skills.paths.includes(skillsDir)) {
        config.skills.paths.push(skillsDir);
      }
    },
  };
};
