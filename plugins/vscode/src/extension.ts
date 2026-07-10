import * as vscode from 'vscode';
import * as fs from 'fs';
import * as path from 'path';
import * as os from 'os';
import { execSync } from 'child_process';

const SERVERS = [
    { id: 'blender',      label: '🟠 Blender',      desc: '3D modeling, animation, rendering' },
    { id: 'gimp',         label: '🖼️ GIMP',          desc: 'Image editing, layers, filters' },
    { id: 'browser',      label: '🌐 Browser',       desc: 'Web automation, scraping, forms' },
    { id: 'libreoffice',  label: '📄 LibreOffice',   desc: 'Writer, Calc, Impress, PDF export' },
    { id: 'obs',          label: '🎬 OBS Studio',    desc: 'Streaming, recording, scenes' },
    { id: 'inkscape',     label: '✏️ Inkscape',      desc: 'SVG vector graphics' },
    { id: 'godot',        label: '🎮 Godot Engine',  desc: 'Game scenes, nodes, GDScript' },
    { id: 'unity',        label: '🎮 Unity',         desc: 'GameObjects, components, C# scripts' },
    { id: 'clihub',       label: '🔗 CLI-Hub Bridge', desc: '50+ CLI-Anything tools via MCP' },
];

export function activate(context: vscode.ExtensionContext) {
    context.subscriptions.push(
        vscode.commands.registerCommand('mcp-anything.listServers', listServers),
        vscode.commands.registerCommand('mcp-anything.install', installServer),
        vscode.commands.registerCommand('mcp-anything.configure', configure),
        vscode.commands.registerCommand('mcp-anything.generate', generateServer),
    );

    // Show welcome on first install
    if (!context.globalState.get('mcp-anything.welcomed')) {
        vscode.window.showInformationMessage(
            'MCP-Anything installed! Use the Command Palette to install MCP servers for Blender, GIMP, Godot, Unity, and more.',
            'Install a Server', 'Dismiss'
        ).then(action => {
            if (action === 'Install a Server') vscode.commands.executeCommand('mcp-anything.install');
        });
        context.globalState.update('mcp-anything.welcomed', true);
    }
}

async function listServers() {
    const python = getPython();
    const items = SERVERS.map(s => ({
        label: s.label,
        description: s.desc,
        detail: isInstalled(python, s.id) ? '✅ Installed' : '❌ Not installed',
        server: s,
    }));
    const pick = await vscode.window.showQuickPick(items, {
        title: 'MCP-Anything: Available Servers',
        placeHolder: 'Select a server to install it',
    });
    if (pick && pick.detail?.includes('Not installed')) {
        const action = await vscode.window.showInformationMessage(
            `Install mcp-anything-${pick.server.id}?`, 'Yes', 'No'
        );
        if (action === 'Yes') await doInstall(python, pick.server.id);
    }
}

async function installServer() {
    const items = SERVERS.map(s => ({
        label: s.label,
        description: s.desc,
        id: s.id,
    }));
    const pick = await vscode.window.showQuickPick(items, {
        title: 'Install MCP-Anything Server',
        placeHolder: 'Which server do you want to install?',
    });
    if (!pick) return;
    await doInstall(getPython(), pick.id);
}

async function doInstall(python: string, serverId: string) {
    const terminal = vscode.window.createTerminal('MCP-Anything Install');
    terminal.show();
    terminal.sendText(`${python} -m pip install mcp-anything-${serverId}`);

    const action = await vscode.window.showInformationMessage(
        `mcp-anything-${serverId} installing... Configure it now?`,
        'Configure Continue.dev', 'Configure Cline', 'Skip'
    );

    if (action === 'Configure Continue.dev') await configureContinue(python, [serverId]);
    else if (action === 'Configure Cline') await configureCline(python, [serverId]);
}

async function configure() {
    const action = await vscode.window.showQuickPick([
        { label: '$(extensions) Continue.dev', description: 'Add MCP servers to Continue.dev config', id: 'continue' },
        { label: '$(robot) Cline', description: 'Add MCP servers to Cline config', id: 'cline' },
        { label: '$(gear) Cursor', description: 'Add MCP servers to Cursor config', id: 'cursor' },
    ], { title: 'Configure MCP-Anything for...' });

    if (!action) return;
    const python = getPython();
    const installed = SERVERS.filter(s => isInstalled(python, s.id)).map(s => s.id);

    if (installed.length === 0) {
        vscode.window.showWarningMessage('No MCP-Anything servers installed. Install one first.');
        return;
    }

    if (action.id === 'continue') await configureContinue(python, installed);
    else if (action.id === 'cline') await configureCline(python, installed);
    else if (action.id === 'cursor') await configureCursor(python, installed);
}

async function configureContinue(python: string, servers: string[]) {
    const configPath = path.join(os.homedir(), '.continue', 'config.json');
    let config: any = {};
    try { config = JSON.parse(fs.readFileSync(configPath, 'utf8')); } catch {}
    config.mcpServers = config.mcpServers || [];

    for (const server of servers) {
        const existing = config.mcpServers.find((s: any) => s.name === `mcp-anything-${server}`);
        if (!existing) {
            config.mcpServers.push({
                name: `mcp-anything-${server}`,
                command: python,
                args: ['-m', `mcp_anything.${server}`],
            });
        }
    }

    fs.mkdirSync(path.dirname(configPath), { recursive: true });
    fs.writeFileSync(configPath, JSON.stringify(config, null, 2));
    vscode.window.showInformationMessage(`Continue.dev configured with ${servers.length} MCP server(s). Restart Continue.dev.`);
}

async function configureCline(python: string, servers: string[]) {
    const configPath = path.join(os.homedir(), 'Library', 'Application Support', 'Code', 'User',
        'globalStorage', 'saoudrizwan.claude-dev', 'settings', 'cline_mcp_settings.json');
    let config: any = { mcpServers: {} };
    try { config = JSON.parse(fs.readFileSync(configPath, 'utf8')); } catch {}
    config.mcpServers = config.mcpServers || {};

    for (const server of servers) {
        config.mcpServers[`mcp-anything-${server}`] = {
            command: python,
            args: ['-m', `mcp_anything.${server}`],
            disabled: false,
            autoApprove: [],
        };
    }

    fs.mkdirSync(path.dirname(configPath), { recursive: true });
    fs.writeFileSync(configPath, JSON.stringify(config, null, 2));
    vscode.window.showInformationMessage(`Cline configured with ${servers.length} MCP server(s).`);
}

async function configureCursor(python: string, servers: string[]) {
    const configPath = path.join(os.homedir(), '.cursor', 'mcp.json');
    let config: any = { mcpServers: {} };
    try { config = JSON.parse(fs.readFileSync(configPath, 'utf8')); } catch {}
    config.mcpServers = config.mcpServers || {};

    for (const server of servers) {
        config.mcpServers[`mcp-anything-${server}`] = {
            command: python,
            args: ['-m', `mcp_anything.${server}`],
        };
    }

    fs.mkdirSync(path.dirname(configPath), { recursive: true });
    fs.writeFileSync(configPath, JSON.stringify(config, null, 2));
    vscode.window.showInformationMessage(`Cursor configured with ${servers.length} MCP server(s). Restart Cursor.`);
}

async function generateServer() {
    const software = await vscode.window.showInputBox({
        title: 'MCP-Anything: Generate New Server',
        prompt: 'Enter software name or GitHub URL (e.g. "audacity" or "https://github.com/org/repo")',
        placeHolder: 'audacity / https://github.com/audacity/audacity',
    });
    if (!software) return;

    const terminal = vscode.window.createTerminal('MCP-Anything Generate');
    terminal.show();
    terminal.sendText(`# Follow HARNESS.md phases to generate MCP server for: ${software}`);
    terminal.sendText(`# Phase 1: Analyze the software`);
    terminal.sendText(`# Phase 2: Design tool groups`);
    terminal.sendText(`# Phase 3: Implement with FastMCP`);
    terminal.sendText(`echo "Read HARNESS.md at: https://github.com/Zaymadkid/mcp-anything/blob/master/HARNESS.md"`);

    vscode.window.showInformationMessage(
        `Generating MCP server for "${software}". Read HARNESS.md for the complete methodology.`,
        'Open HARNESS.md'
    ).then(action => {
        if (action === 'Open HARNESS.md') {
            vscode.env.openExternal(vscode.Uri.parse('https://github.com/Zaymadkid/mcp-anything/blob/master/HARNESS.md'));
        }
    });
}

function getPython(): string {
    const config = vscode.workspace.getConfiguration('mcpAnything');
    return config.get<string>('pythonPath') || 'python3';
}

function isInstalled(python: string, server: string): boolean {
    try {
        execSync(`${python} -c "import mcp_anything.${server}"`, { stdio: 'pipe' });
        return true;
    } catch {
        return false;
    }
}

export function deactivate() {}
