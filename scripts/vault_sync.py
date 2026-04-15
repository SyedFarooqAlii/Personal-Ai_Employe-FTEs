"""
Vault Sync Manager - Platinum Tier

Manages secure synchronization between Cloud and Local vaults.
NEVER syncs secrets (.env, tokens, credentials).

Architecture:
- Cloud → Local: Drafts, updates, signals
- Local → Cloud: Completed tasks, status updates
- NEVER: Secrets, tokens, credentials

Usage:
    python vault_sync.py Vault --mode cloud --remote origin
    python vault_sync.py Vault --mode local --remote origin
"""

import sys
import json
import logging
import subprocess
from pathlib import Path
from datetime import datetime
from typing import List, Dict
import os

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger('VaultSync')


class VaultSyncManager:
    """Manages secure vault sync between Cloud and Local."""

    # Files that should NEVER be synced
    SECRET_FILES = [
        '.env',
        '.env.example',
        'token.json',
        'token_email.json',
        'credentials.json',
        '*.key',
        '*.pem',
        'sessions/',
        'whatsapp_session/',
        '.git/',
    ]

    # Files that SHOULD be synced
    SYNC_FILES = [
        '*.md',
        'Drafts/',
        'Needs_Action/',
        'Approved/',
        'Done/',
        'Rejected/',
        'Plans/',
        'Briefings/',
        'Accounting/',
        'Invoices/',
        'Logs/*.log',
        'Logs/Audit/*.jsonl',
        'Dashboard.md',
        'Business_Goals.md',
        'Company_Handbook.md',
    ]

    def __init__(self, vault_path: str, mode: str = 'cloud', remote: str = 'origin'):
        """
        Initialize Vault Sync Manager.
        
        Args:
            vault_path: Path to Obsidian vault
            mode: 'cloud' or 'local'
            remote: Git remote name
        """
        self.vault_path = Path(vault_path)
        self.mode = mode
        self.remote = remote
        
        # Verify vault path
        if not self.vault_path.exists():
            raise ValueError(f"Vault path does not exist: {vault_path}")
        
        # Verify git repo
        if not (self.vault_path / '.git').exists():
            raise ValueError(f"Not a git repository: {vault_path}")
        
        logger.info(f"Vault Sync Manager initialized ({mode} mode)")

    def sync_to_remote(self) -> bool:
        """
        Sync changes to remote repository.
        
        Returns:
            True if successful
        """
        try:
            logger.info(f"[{self.mode.upper()}] Syncing to remote...")
            
            # Pull latest changes first
            self._git_pull()
            
            # Add allowed files
            self._git_add_sync_files()
            
            # Commit if changes
            if self._has_changes():
                self._git_commit()
                self._git_push()
                logger.info(f"[{self.mode.upper()}] Synced to remote")
                return True
            else:
                logger.debug(f"[{self.mode.upper()}] No changes to sync")
                return True
                
        except Exception as e:
            logger.error(f"[{self.mode.upper()}] Sync failed: {e}")
            return False

    def sync_from_remote(self) -> bool:
        """
        Sync changes from remote repository.
        
        Returns:
            True if successful
        """
        try:
            logger.info(f"[{self.mode.upper()}] Syncing from remote...")
            
            # Stash local changes
            self._git_stash()
            
            # Pull changes
            self._git_pull()
            
            # Restore stashed changes
            self._git_stash_pop()
            
            logger.info(f"[{self.mode.upper()}] Synced from remote")
            return True
            
        except Exception as e:
            logger.error(f"[{self.mode.upper()}] Sync failed: {e}")
            return False

    def verify_no_secrets(self) -> List[str]:
        """
        Verify no secret files are staged for commit.
        
        Returns:
            List of secret files found (should be empty)
        """
        secret_files_found = []
        
        for pattern in self.SECRET_FILES:
            if '*' in pattern:
                # Glob pattern
                for file in self.vault_path.glob(pattern):
                    if file.exists():
                        secret_files_found.append(str(file.relative_to(self.vault_path)))
            else:
                file = self.vault_path / pattern
                if file.exists():
                    secret_files_found.append(str(file.relative_to(self.vault_path)))
        
        if secret_files_found:
            logger.warning(f"SECRET FILES FOUND: {secret_files_found}")
            logger.warning("These should NOT be committed or synced!")
        
        return secret_files_found

    def create_gitignore(self) -> Path:
        """
        Create .gitignore file to prevent secret syncing.
        
        Returns:
            Path to created .gitignore
        """
        gitignore_path = self.vault_path / '.gitignore'
        
        gitignore_content = """# Vault Sync - Platinum Tier Security
# NEVER sync these files between Cloud and Local

# Environment files (contain secrets)
.env
.env.*
!.env.example

# Token files
token.json
token_*.json
credentials.json

# Key files
*.key
*.pem
*.crt

# Session files
sessions/
whatsapp_session/
*.session

# OS files
.DS_Store
Thumbs.db
desktop.ini

# Python
__pycache__/
*.pyc
*.pyo
.venv/
venv/

# IDE
.vscode/
.idea/

# Logs (keep only recent)
Logs/*.json
!Logs/*.log
!Logs/Audit/
"""
        
        gitignore_path.write_text(gitignore_content, encoding='utf-8')
        logger.info(f"Created .gitignore at: {gitignore_path}")
        
        return gitignore_path

    def _git_pull(self) -> None:
        """Pull from remote."""
        result = subprocess.run(
            ['git', 'pull', '--rebase', self.remote, 'main'],
            cwd=str(self.vault_path),
            capture_output=True,
            text=True,
            timeout=30
        )
        
        if result.returncode != 0:
            logger.warning(f"Git pull warning: {result.stderr}")

    def _git_push(self) -> None:
        """Push to remote."""
        result = subprocess.run(
            ['git', 'push', self.remote, 'main'],
            cwd=str(self.vault_path),
            capture_output=True,
            text=True,
            timeout=30
        )
        
        if result.returncode != 0:
            raise RuntimeError(f"Git push failed: {result.stderr}")

    def _git_add_sync_files(self) -> None:
        """Add only files that are safe to sync."""
        for pattern in self.SYNC_FILES:
            if '*' in pattern:
                for file in self.vault_path.glob(pattern):
                    if file.exists() and file.is_file():
                        subprocess.run(
                            ['git', 'add', str(file.relative_to(self.vault_path))],
                            cwd=str(self.vault_path),
                            capture_output=True
                        )
            else:
                file = self.vault_path / pattern
                if file.exists():
                    subprocess.run(
                        ['git', 'add', str(file.relative_to(self.vault_path))],
                        cwd=str(self.vault_path),
                        capture_output=True
                    )

    def _has_changes(self) -> bool:
        """Check if there are staged changes."""
        result = subprocess.run(
            ['git', 'diff', '--cached', '--quiet'],
            cwd=str(self.vault_path),
            capture_output=True
        )
        return result.returncode != 0

    def _git_commit(self) -> None:
        """Commit staged changes."""
        result = subprocess.run(
            ['git', 'commit', '-m', f'{self.mode.title()} sync: {datetime.now().isoformat()}'],
            cwd=str(self.vault_path),
            capture_output=True,
            text=True,
            timeout=10
        )
        
        if result.returncode != 0:
            logger.warning(f"Git commit warning: {result.stderr}")

    def _git_stash(self) -> None:
        """Stash local changes."""
        subprocess.run(
            ['git', 'stash', 'push', '-m', f'Local stash: {datetime.now().isoformat()}'],
            cwd=str(self.vault_path),
            capture_output=True
        )

    def _git_stash_pop(self) -> None:
        """Pop stashed changes."""
        subprocess.run(
            ['git', 'stash', 'pop'],
            cwd=str(self.vault_path),
            capture_output=True
        )


def main():
    """Main entry point."""
    if len(sys.argv) < 2:
        print("Vault Sync Manager - Platinum Tier")
        print()
        print("Usage: python vault_sync.py <vault_path> [options]")
        print()
        print("Options:")
        print("  --mode <cloud|local>  Sync mode (default: cloud)")
        print("  --remote <name>       Git remote name (default: origin)")
        print("  --verify              Check for secret files")
        print("  --create-gitignore    Create .gitignore file")
        print()
        print("Examples:")
        print("  python vault_sync.py Vault --mode cloud")
        print("  python vault_sync.py Vault --mode local --verify")
        sys.exit(1)

    vault_path = sys.argv[1]
    
    # Parse options
    mode = 'cloud'
    remote = 'origin'
    verify = False
    create_gitignore = False
    
    i = 2
    while i < len(sys.argv):
        if sys.argv[i] == '--mode' and i + 1 < len(sys.argv):
            mode = sys.argv[i + 1]
            i += 2
        elif sys.argv[i] == '--remote' and i + 1 < len(sys.argv):
            remote = sys.argv[i + 1]
            i += 2
        elif sys.argv[i] == '--verify':
            verify = True
            i += 1
        elif sys.argv[i] == '--create-gitignore':
            create_gitignore = True
            i += 1
        else:
            i += 1

    try:
        sync = VaultSyncManager(vault_path, mode=mode, remote=remote)
        
        if create_gitignore:
            sync.create_gitignore()
            print("[OK] .gitignore created")
        
        if verify:
            secrets = sync.verify_no_secrets()
            if secrets:
                print(f"[WARNING] Secret files found: {secrets}")
            else:
                print("[OK] No secret files found")
        
        # Sync
        print(f"[{mode.upper()}] Starting sync...")
        sync.sync_from_remote()
        sync.sync_to_remote()
        print(f"[{mode.upper()}] Sync complete")
        
    except Exception as e:
        print(f"[ERROR] {e}")
        logging.exception("Detailed error:")
        sys.exit(1)


if __name__ == "__main__":
    main()
