#!/usr/bin/env python3
"""
Canva MCP Server - Setup Assistant

This script helps you set up the Canva MCP Server by:
1. Checking prerequisites
2. Installing dependencies
3. Configuring Claude Desktop
4. Testing the connection
"""

import os
import sys
import json
import subprocess
import platform
from pathlib import Path

def print_header(text):
    """Print a formatted header."""
    print("\n" + "=" * 60)
    print(f"  {text}")
    print("=" * 60 + "\n")

def print_success(text):
    """Print success message."""
    print(f"✅ {text}")

def print_error(text):
    """Print error message."""
    print(f"❌ {text}")

def print_info(text):
    """Print info message."""
    print(f"ℹ️  {text}")

def check_python_version():
    """Check if Python version is 3.10 or higher."""
    print_header("Checking Python Version")
    version = sys.version_info
    print(f"Python version: {version.major}.{version.minor}.{version.micro}")
    
    if version.major >= 3 and version.minor >= 10:
        print_success("Python version is compatible")
        return True
    else:
        print_error("Python 3.10 or higher is required")
        return False

def install_dependencies():
    """Install required Python packages."""
    print_header("Installing Dependencies")
    
    try:
        print("Installing packages from requirements.txt...")
        subprocess.check_call([
            sys.executable, "-m", "pip", "install", "-r", "requirements.txt"
        ])
        print_success("Dependencies installed successfully")
        return True
    except subprocess.CalledProcessError:
        print_error("Failed to install dependencies")
        return False

def get_config_path():
    """Get the path to Claude Desktop configuration file."""
    system = platform.system()
    
    if system == "Darwin":  # macOS
        return Path.home() / "Library/Application Support/Claude/claude_desktop_config.json"
    elif system == "Windows":
        return Path(os.getenv("APPDATA")) / "Claude/claude_desktop_config.json"
    elif system == "Linux":
        return Path.home() / ".config/Claude/claude_desktop_config.json"
    else:
        return None

def get_server_path():
    """Get absolute path to the server file."""
    return Path(__file__).parent / "canva_mcp_server.py"

def configure_claude_desktop():
    """Configure Claude Desktop with MCP server."""
    print_header("Configuring Claude Desktop")
    
    config_path = get_config_path()
    if config_path is None:
        print_error("Unsupported operating system")
        return False
    
    print(f"Configuration file: {config_path}")
    
    # Get API credentials
    print("\nPlease enter your Canva API credentials:")
    print("(Get these from https://www.canva.com/developers/)\n")
    
    api_key = input("Canva API Key: ").strip()
    client_id = input("Canva Client ID: ").strip()
    client_secret = input("Canva Client Secret: ").strip()
    
    if not all([api_key, client_id, client_secret]):
        print_error("All credentials are required")
        return False
    
    # Create configuration
    server_path = str(get_server_path().absolute())
    
    config = {
        "mcpServers": {
            "canva": {
                "command": "python" if platform.system() != "Windows" else "python.exe",
                "args": [server_path],
                "env": {
                    "CANVA_API_KEY": api_key,
                    "CANVA_CLIENT_ID": client_id,
                    "CANVA_CLIENT_SECRET": client_secret
                }
            }
        }
    }
    
    # Load existing config if it exists
    if config_path.exists():
        print_info("Existing configuration found. Merging...")
        try:
            with open(config_path, 'r') as f:
                existing_config = json.load(f)
                if "mcpServers" in existing_config:
                    existing_config["mcpServers"]["canva"] = config["mcpServers"]["canva"]
                    config = existing_config
        except Exception as e:
            print_error(f"Error reading existing config: {e}")
            return False
    
    # Write configuration
    try:
        config_path.parent.mkdir(parents=True, exist_ok=True)
        with open(config_path, 'w') as f:
            json.dump(config, f, indent=2)
        print_success("Configuration file updated")
        print_info(f"Server path: {server_path}")
        return True
    except Exception as e:
        print_error(f"Error writing configuration: {e}")
        return False

def verify_setup():
    """Verify the setup is correct."""
    print_header("Verifying Setup")
    
    # Check if server file exists
    server_path = get_server_path()
    if server_path.exists():
        print_success(f"Server file found: {server_path}")
    else:
        print_error(f"Server file not found: {server_path}")
        return False
    
    # Check if config file exists
    config_path = get_config_path()
    if config_path and config_path.exists():
        print_success(f"Configuration file found: {config_path}")
        try:
            with open(config_path, 'r') as f:
                config = json.load(f)
                if "mcpServers" in config and "canva" in config["mcpServers"]:
                    print_success("Canva MCP server configured")
                else:
                    print_error("Canva MCP server not found in configuration")
                    return False
        except Exception as e:
            print_error(f"Error reading configuration: {e}")
            return False
    else:
        print_error("Configuration file not found")
        return False
    
    return True

def print_next_steps():
    """Print next steps for the user."""
    print_header("Setup Complete! 🎉")
    
    print("Next steps:")
    print("\n1. Restart Claude Desktop")
    print("   - Quit Claude Desktop completely")
    print("   - Reopen Claude Desktop")
    
    print("\n2. Test the integration")
    print("   - Open a new conversation in Claude")
    print("   - Try: 'Search for business card templates in Canva'")
    
    print("\n3. Explore the capabilities")
    print("   - Search for designs")
    print("   - Get design details")
    print("   - Extract content from designs")
    print("   - Browse multi-page documents")
    
    print("\n4. Review documentation")
    print("   - README.md: Full documentation")
    print("   - QUICKSTART.md: Quick reference guide")
    
    print("\nFor help and troubleshooting, see README.md")
    print("\n" + "=" * 60 + "\n")

def main():
    """Main setup function."""
    print("\n" + "=" * 60)
    print("  Canva MCP Server - Setup Assistant")
    print("=" * 60)
    
    # Check prerequisites
    if not check_python_version():
        sys.exit(1)
    
    # Install dependencies
    if not install_dependencies():
        print_error("Setup failed at dependency installation")
        sys.exit(1)
    
    # Configure Claude Desktop
    if not configure_claude_desktop():
        print_error("Setup failed at configuration")
        sys.exit(1)
    
    # Verify setup
    if not verify_setup():
        print_error("Setup verification failed")
        sys.exit(1)
    
    # Print next steps
    print_next_steps()

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\nSetup cancelled by user")
        sys.exit(1)
    except Exception as e:
        print_error(f"Unexpected error: {e}")
        sys.exit(1)
