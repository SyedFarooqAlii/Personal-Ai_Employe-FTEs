"""
AI Employee - Unified Watcher Starter

Starts all configured watchers for the AI Employee system.
Silver Tier: Gmail, WhatsApp, LinkedIn, and Filesystem watchers.

Usage:
    python start_all_watchers.py Vault [--all|--gmail|--whatsapp|--linkedin|--file]
"""

import sys
import subprocess
import threading
import time
from pathlib import Path
from datetime import datetime


# Watcher configurations
WATCHERS = {
    'gmail': {
        'name': 'Gmail Watcher',
        'script': 'gmail_watcher.py',
        'args': ['--interval', '120'],
        'enabled': True
    },
    'whatsapp': {
        'name': 'WhatsApp Watcher',
        'script': 'whatsapp_watcher.py',
        'args': ['--interval', '30'],
        'enabled': True
    },
    'linkedin': {
        'name': 'LinkedIn Watcher',
        'script': 'linkedin_watcher.py',
        'args': ['--interval', '300'],
        'enabled': True
    },
    'file': {
        'name': 'Filesystem Watcher',
        'script': 'filesystem_watcher.py',
        'args': [],
        'enabled': True
    }
}


def run_watcher(name: str, config: dict, vault_path: str):
    """Run a single watcher in a separate thread."""
    script_dir = Path(__file__).parent
    script_path = script_dir / config['script']
    
    if not script_path.exists():
        print(f"[{name}] Script not found: {script_path}")
        return
    
    cmd = [
        sys.executable,
        str(script_path),
        vault_path
    ] + config['args']
    
    print(f"[{name}] Starting...")
    print(f"[{name}] Command: {' '.join(cmd)}")
    print(f"[{name}] Log: {vault_path}/Logs/{datetime.now().strftime('%Y-%m-%d')}_{name.lower().replace(' ', '_')}.log")
    print()
    
    try:
        subprocess.run(cmd, check=True)
    except KeyboardInterrupt:
        print(f"\n[{name}] Stopped by user")
    except subprocess.CalledProcessError as e:
        print(f"[{name}] Error: {e}")
    except Exception as e:
        print(f"[{name}] Error: {e}")


def start_all_watchers(vault_path: str, specific_watchers: list = None):
    """Start all enabled watchers."""
    print("=" * 60)
    print("AI Employee - Silver Tier Watcher Suite")
    print("=" * 60)
    print()
    print(f"Vault: {vault_path}")
    print(f"Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print()
    
    # Determine which watchers to start
    watchers_to_start = []
    if specific_watchers:
        for w in specific_watchers:
            if w in WATCHERS:
                watchers_to_start.append((w, WATCHERS[w]))
    else:
        watchers_to_start = [(k, v) for k, v in WATCHERS.items() if v['enabled']]
    
    if not watchers_to_start:
        print("No watchers to start!")
        return
    
    print(f"Starting {len(watchers_to_start)} watcher(s):")
    for key, config in watchers_to_start:
        print(f"  - {config['name']}")
    print()
    print("Press Ctrl+C to stop all watchers")
    print("=" * 60)
    print()
    
    # Start watchers in separate threads
    threads = []
    for key, config in watchers_to_start:
        t = threading.Thread(
            target=run_watcher,
            args=(config['name'], config, vault_path),
            daemon=True
        )
        t.start()
        threads.append(t)
        time.sleep(2)  # Stagger starts
    
    # Wait for all threads
    for t in threads:
        t.join()


def main():
    import argparse
    
    parser = argparse.ArgumentParser(
        description='AI Employee - Start all watchers'
    )
    parser.add_argument(
        'vault_path',
        help='Path to your Obsidian vault'
    )
    parser.add_argument(
        '--all',
        action='store_true',
        help='Start all watchers'
    )
    parser.add_argument(
        '--gmail',
        action='store_true',
        help='Start Gmail Watcher only'
    )
    parser.add_argument(
        '--whatsapp',
        action='store_true',
        help='Start WhatsApp Watcher only'
    )
    parser.add_argument(
        '--linkedin',
        action='store_true',
        help='Start LinkedIn Watcher only'
    )
    parser.add_argument(
        '--file',
        action='store_true',
        help='Start Filesystem Watcher only'
    )
    
    args = parser.parse_args()
    
    # Validate vault path
    vault_path = Path(args.vault_path)
    if not vault_path.exists():
        print(f"Error: Vault path does not exist: {args.vault_path}")
        sys.exit(1)
    
    # Determine which watchers to start
    specific = []
    if args.gmail:
        specific.append('gmail')
    if args.whatsapp:
        specific.append('whatsapp')
    if args.linkedin:
        specific.append('linkedin')
    if args.file:
        specific.append('file')
    
    # Default to all if none specified
    if not specific:
        specific = None
    
    start_all_watchers(str(vault_path), specific)


if __name__ == "__main__":
    main()
