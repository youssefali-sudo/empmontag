# Empmontag support for Visual Studio Code

This preview extension associates `.emp` files with Empmontag, adds syntax highlighting, bracket/quote handling, line comments, indentation, and starter snippets.

## Install locally

1. Open this `editors/vscode` folder in Visual Studio Code.
2. Copy it into your VS Code extensions folder, or package it with the VS Code Extension Manager (`vsce`) when you have Node.js available.
3. Reopen a `.emp` file and select **Empmontag** if prompted.

This is editor-language support only. It does not yet provide a debugger, language server, autocomplete, or integrated runtime. Those require the Empmontag CLI/LSP to be implemented.
