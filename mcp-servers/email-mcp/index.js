#!/usr/bin/env node
/**
 * Email MCP Server
 * 
 * Sends emails via Gmail API using Model Context Protocol (MCP)
 * 
 * Usage:
 *   node index.js
 * 
 * MCP Tools:
 *   - send_email: Send an email
 *   - draft_email: Create email draft
 *   - search_emails: Search Gmail
 */

import { Server } from '@modelcontextprotocol/sdk/server/index.js';
import { StdioServerTransport } from '@modelcontextprotocol/sdk/server/stdio.js';
import {
  CallToolRequestSchema,
  ListToolsRequestSchema,
} from '@modelcontextprotocol/sdk/types.js';
import { google } from 'googleapis';
import { readFileSync, existsSync } from 'fs';
import { fileURLToPath } from 'url';
import { dirname, join } from 'path';

const __dirname = dirname(fileURLToPath(import.meta.url));

// Load credentials
const CREDENTIALS_PATH = join(__dirname, '..', '..', 'credentials.json');
const TOKEN_PATH = join(__dirname, '..', '..', 'token.json');

let oauth2Client;

function loadCredentials() {
  if (!existsSync(CREDENTIALS_PATH)) {
    console.error('credentials.json not found');
    process.exit(1);
  }
  const credentials = JSON.parse(readFileSync(CREDENTIALS_PATH, 'utf-8'));
  oauth2Client = new google.auth.OAuth2(
    credentials.client_id,
    credentials.client_secret,
    credentials.redirect_uris[0]
  );
  
  if (existsSync(TOKEN_PATH)) {
    const token = JSON.parse(readFileSync(TOKEN_PATH, 'utf-8'));
    oauth2Client.setCredentials(token);
  }
}

// MCP Server
const server = new Server(
  {
    name: 'email-mcp-server',
    version: '1.0.0',
  },
  {
    capabilities: {
      tools: {},
    },
  }
);

// List available tools
server.setRequestHandler(ListToolsRequestSchema, async () => {
  return {
    tools: [
      {
        name: 'send_email',
        description: 'Send an email via Gmail API',
        inputSchema: {
          type: 'object',
          properties: {
            to: { type: 'string', description: 'Recipient email address' },
            subject: { type: 'string', description: 'Email subject' },
            body: { type: 'string', description: 'Email body text' },
            cc: { type: 'array', items: { type: 'string' }, description: 'CC recipients' },
            attachments: { type: 'array', items: { type: 'string' }, description: 'Attachment file paths' },
          },
          required: ['to', 'subject', 'body'],
        },
      },
      {
        name: 'draft_email',
        description: 'Create an email draft (does not send)',
        inputSchema: {
          type: 'object',
          properties: {
            to: { type: 'string' },
            subject: { type: 'string' },
            body: { type: 'string' },
          },
          required: ['to', 'subject', 'body'],
        },
      },
      {
        name: 'search_emails',
        description: 'Search Gmail for emails',
        inputSchema: {
          type: 'object',
          properties: {
            query: { type: 'string', description: 'Gmail search query' },
            maxResults: { type: 'number', default: 10 },
          },
          required: ['query'],
        },
      },
    ],
  };
});

// Handle tool calls
server.setRequestHandler(CallToolRequestSchema, async (request) => {
  const { name, arguments: args } = request.params;
  
  try {
    if (name === 'send_email') {
      return await sendEmail(args);
    } else if (name === 'draft_email') {
      return await draftEmail(args);
    } else if (name === 'search_emails') {
      return await searchEmails(args);
    } else {
      throw new Error(`Unknown tool: ${name}`);
    }
  } catch (error) {
    return {
      content: [{ type: 'text', text: `Error: ${error.message}` }],
      isError: true,
    };
  }
});

async function sendEmail(args) {
  const { to, subject, body, cc = [], attachments = [] } = args;
  
  const gmail = google.gmail({ version: 'v1', auth: oauth2Client });
  
  // Create email message
  const message = createMessage(to, subject, body, cc, attachments);
  
  // Send email
  const result = await gmail.users.messages.send({
    userId: 'me',
    requestBody: message,
  });
  
  return {
    content: [
      {
        type: 'text',
        text: `Email sent successfully! Message ID: ${result.data.id}`,
      },
    ],
  };
}

async function draftEmail(args) {
  const { to, subject, body } = args;
  
  const gmail = google.gmail({ version: 'v1', auth: oauth2Client });
  
  const message = createMessage(to, subject, body);
  
  const result = await gmail.users.drafts.create({
    userId: 'me',
    requestBody: message,
  });
  
  return {
    content: [
      {
        type: 'text',
        text: `Draft created successfully! Draft ID: ${result.data.id}`,
      },
    ],
  };
}

async function searchEmails(args) {
  const { query, maxResults = 10 } = args;
  
  const gmail = google.gmail({ version: 'v1', auth: oauth2Client });
  
  const result = await gmail.users.messages.list({
    userId: 'me',
    q: query,
    maxResults,
  });
  
  return {
    content: [
      {
        type: 'text',
        text: `Found ${result.data.messages?.length || 0} emails`,
      },
    ],
  };
}

function createMessage(to, subject, body, cc = [], attachments = []) {
  const { createMessage: createEmail } = await import('mime');
  
  const email = [
    `To: ${to}`,
    `CC: ${cc.join(', ')}`,
    `Subject: ${subject}`,
    'MIME-Version: 1.0',
    'Content-Type: text/plain; charset=utf-8',
    '',
    body,
  ].join('\n');
  
  return {
    raw: Buffer.from(email).toString('base64url'),
  };
}

// Initialize
loadCredentials();

// Start server
async function main() {
  const transport = new StdioServerTransport();
  await server.connect(transport);
  console.error('Email MCP Server running on stdio');
}

main().catch((error) => {
  console.error('Fatal error:', error);
  process.exit(1);
});
