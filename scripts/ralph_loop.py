"""
Ralph Wiggum Loop Integration - Gold Tier

Implements the Ralph Wiggum persistence pattern for autonomous multi-step task completion.
This script acts as a Stop hook that keeps Claude/Qwen iterating until tasks are complete.

Architecture:
1. Orchestrator creates state file with prompt
2. AI works on task
3. AI tries to exit
4. This hook checks: Is task file in /Done?
5. YES → Allow exit (complete)
6. NO → Block exit, re-inject prompt (loop continues)

Usage:
    python ralph_loop.py Vault "Process all files in Needs_Action" --max-iterations 10
    python ralph_loop.py Vault --check-completion --task-file "TASK_001.md"
"""

import sys
import json
import logging
import subprocess
import os
from pathlib import Path
from datetime import datetime, timedelta
from typing import Dict, Any, List, Optional
import time


class RalphLoop:
    """Ralph Wiggum Loop for autonomous task completion."""

    def __init__(self, vault_path: str, max_iterations: int = 10,
                 completion_check_interval: int = 5):
        """
        Initialize Ralph Loop.
        
        Args:
            vault_path: Path to Obsidian vault
            max_iterations: Maximum loop iterations before giving up
            completion_check_interval: Seconds between completion checks
        """
        self.vault_path = Path(vault_path)
        self.max_iterations = max_iterations
        self.check_interval = completion_check_interval
        
        # Define folders
        self.needs_action = self.vault_path / 'Needs_Action'
        self.done = self.vault_path / 'Done'
        self.plans = self.vault_path / 'Plans'
        self.logs_dir = self.vault_path / 'Logs'
        
        # State
        self.iteration = 0
        self.running = False
        self.current_task = None
        
        # Ensure directories exist
        for folder in [self.needs_action, self.done, self.plans, self.logs_dir]:
            folder.mkdir(parents=True, exist_ok=True)
        
        # Set up logging
        self.logger = logging.getLogger('RalphLoop')
        self.logger.setLevel(logging.INFO)
        
        handler = logging.StreamHandler()
        handler.setFormatter(logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        ))
        self.logger.addHandler(handler)

    def start_loop(self, prompt: str, task_file: str = None) -> bool:
        """
        Start the Ralph Wiggum loop.
        
        Args:
            prompt: Initial prompt for the AI
            task_file: Optional specific task file to process
            
        Returns:
            True if task completed successfully, False otherwise
        """
        self.running = True
        self.iteration = 0
        
        self.logger.info("=" * 60)
        self.logger.info("Starting Ralph Wiggum Loop for Autonomous Task Completion")
        self.logger.info("=" * 60)
        self.logger.info(f"Vault: {self.vault_path}")
        self.logger.info(f"Max Iterations: {self.max_iterations}")
        self.logger.info(f"Prompt: {prompt[:100]}...")
        self.logger.info("")
        
        # Create state file if task_file specified
        if task_file:
            self.current_task = self.needs_action / task_file
            self._create_state_file(task_file, prompt)
        
        while self.running and self.iteration < self.max_iterations:
            self.iteration += 1
            
            self.logger.info(f"--- Iteration {self.iteration}/{self.max_iterations} ---")
            
            # Trigger AI with prompt
            success = self._trigger_ai(prompt)
            
            if not success:
                self.logger.error("AI execution failed")
                self._log_iteration("failed")
                continue
            
            # Check if task is complete
            if self._check_completion():
                self.logger.info("✅ Task completed successfully!")
                self._log_iteration("completed")
                self.running = False
                return True
            
            # Check if we should continue
            if not self._should_continue():
                self.logger.warning("Task cannot be completed - stopping loop")
                self._log_iteration("abandoned")
                self.running = False
                return False
            
            self.logger.info("Task not complete - continuing loop...")
            self._log_iteration("continuing")
            
            # Wait before next iteration
            time.sleep(self.check_interval)
        
        # Max iterations reached
        if self.iteration >= self.max_iterations:
            self.logger.error(f"❌ Max iterations ({self.max_iterations}) reached")
            self._log_iteration("max_iterations_reached")
            return False
        
        return False

    def _trigger_ai(self, prompt: str) -> bool:
        """
        Trigger AI (Qwen Code) with the prompt.

        Args:
            prompt: Prompt to send to AI

        Returns:
            True if AI executed successfully
        """
        try:
            self.logger.info("Triggering Qwen Code...")

            # Build Qwen Code command
            # Using --approval-mode=yolo for autonomous operation
            # Note: Qwen CLI uses -p for prompt and changes directory automatically
            cmd = [
                'qwen',
                '-p', prompt,
                '--approval-mode=yolo'
            ]

            # Set UTF-8 encoding for Windows
            env = os.environ.copy()
            env['PYTHONIOENCODING'] = 'utf-8'
            
            # Change to vault directory before running Qwen
            import subprocess
            original_dir = os.getcwd()
            try:
                os.chdir(str(self.vault_path))
                
                # Run Qwen Code
                result = subprocess.run(
                    cmd,
                    capture_output=True,
                    text=True,
                    timeout=300,  # 5 minute timeout
                    shell=True,  # Use shell on Windows for .cmd files
                    env=env,
                    encoding='utf-8',
                    errors='replace'
                )

                if result.returncode == 0:
                    self.logger.info("Qwen Code completed")
                    return True
                else:
                    self.logger.error(f"Qwen Code failed: {result.stderr[:500]}")
                    return False
                    
            finally:
                # Restore original directory
                os.chdir(original_dir)

        except subprocess.TimeoutExpired:
            self.logger.error("Qwen Code timed out after 5 minutes")
            return False
        except FileNotFoundError:
            self.logger.error("Qwen Code not found. Install with: npm install -g @anthropic/qwen-code")
            return False
        except Exception as e:
            self.logger.error(f"Error triggering AI: {e}")
            return False

    def _check_completion(self) -> bool:
        """
        Check if the task is complete.
        
        Completion criteria:
        1. Task file moved to /Done folder
        2. OR state file marked as 'completed'
        3. OR completion promise detected in output
        
        Returns:
            True if task is complete
        """
        # If we have a specific task file, check if it moved to Done
        if self.current_task:
            done_file = self.done / self.current_task.name
            if done_file.exists():
                self.logger.info(f"Task file found in Done: {done_file.name}")
                return True
            
            # Check if file still exists in Needs_Action
            if not self.current_task.exists():
                # File was moved somewhere - check if it's in Done
                for done_file in self.done.iterdir():
                    if done_file.name == self.current_task.name:
                        return True
                self.logger.warning("Task file disappeared but not in Done")
        
        # Check for completion marker files
        completion_marker = self.vault_path / '.ralph_complete'
        if completion_marker.exists():
            content = completion_marker.read_text()
            if 'TASK_COMPLETE' in content:
                self.logger.info("Completion marker found")
                completion_marker.unlink()  # Clean up
                return True
        
        # Check Plans folder for completed plans
        if self.plans.exists():
            for plan_file in self.plans.iterdir():
                if plan_file.suffix == '.md':
                    content = plan_file.read_text()
                    if 'All tasks completed' in content or '[x]' in content:
                        # Check if all checkboxes are marked
                        checkboxes = [l for l in content.split('\n') if '- [' in l]
                        if checkboxes:
                            checked = [l for l in checkboxes if '- [x]' in l]
                            if len(checked) == len(checkboxes):
                                self.logger.info(f"All tasks completed in {plan_file.name}")
                                return True
        
        return False

    def _should_continue(self) -> bool:
        """
        Check if the loop should continue.
        
        Returns:
            True if loop should continue, False if should stop
        """
        # Check if there are still pending items
        pending_count = len(list(self.needs_action.iterdir()))
        
        if pending_count == 0 and not self.current_task:
            self.logger.info("No pending items remaining")
            return False
        
        # Check for error states
        error_files = list((self.vault_path / 'Rejected').iterdir()) if (self.vault_path / 'Rejected').exists() else []
        
        if error_files:
            self.logger.warning(f"{len(error_files)} items rejected")
        
        return True

    def _create_state_file(self, task_file: str, prompt: str) -> None:
        """Create state file for tracking."""
        state = {
            'task_file': task_file,
            'prompt': prompt,
            'started': datetime.now().isoformat(),
            'iteration': 0,
            'status': 'running'
        }
        
        state_file = self.logs_dir / 'ralph_state.json'
        with open(state_file, 'w', encoding='utf-8') as f:
            json.dump(state, f, indent=2)

    def _log_iteration(self, status: str) -> None:
        """Log iteration to audit trail."""
        log_entry = {
            'timestamp': datetime.now().isoformat(),
            'iteration': self.iteration,
            'status': status,
            'task_file': str(self.current_task) if self.current_task else None
        }
        
        log_file = self.logs_dir / 'ralph_iterations.jsonl'
        with open(log_file, 'a', encoding='utf-8') as f:
            f.write(json.dumps(log_entry) + '\n')
        
        # Update state file
        state_file = self.logs_dir / 'ralph_state.json'
        if state_file.exists():
            with open(state_file, 'r', encoding='utf-8') as f:
                state = json.load(f)
            state['iteration'] = self.iteration
            state['status'] = status
            state['last_updated'] = datetime.now().isoformat()
            with open(state_file, 'w', encoding='utf-8') as f:
                json.dump(state, f, indent=2)

    def check_completion_status(self, task_file: str) -> Dict[str, Any]:
        """
        Check completion status for a specific task.
        
        Args:
            task_file: Task file name to check
            
        Returns:
            Status dictionary
        """
        task_path = self.needs_action / task_file
        done_path = self.done / task_file
        
        status = {
            'task_file': task_file,
            'in_needs_action': task_path.exists(),
            'in_done': done_path.exists(),
            'completed': done_path.exists(),
            'checked_at': datetime.now().isoformat()
        }
        
        # Check state file
        state_file = self.logs_dir / 'ralph_state.json'
        if state_file.exists():
            with open(state_file, 'r', encoding='utf-8') as f:
                state = json.load(f)
                status['state'] = state
        
        return status


def main():
    """Main entry point."""
    if len(sys.argv) < 2:
        print("Ralph Wiggum Loop Integration - Gold Tier")
        print()
        print("Usage: python ralph_loop.py <vault_path> [options]")
        print()
        print("Options:")
        print("  <prompt>                    Start loop with prompt")
        print("  --check-completion          Check completion status")
        print("  --task-file <file>          Specific task file to process")
        print("  --max-iterations <N>        Maximum iterations (default: 10)")
        print()
        print("Examples:")
        print('  python ralph_loop.py Vault "Process all files in Needs_Action" --max-iterations 10')
        print("  python ralph_loop.py Vault --check-completion --task-file TASK_001.md")
        sys.exit(1)

    vault_path = sys.argv[1]
    
    # Check for special flags
    if '--check-completion' in sys.argv:
        # Find task file
        task_file = None
        for i, arg in enumerate(sys.argv):
            if arg == '--task-file' and i + 1 < len(sys.argv):
                task_file = sys.argv[i + 1]
        
        if not task_file:
            print("[ERROR] --task-file required with --check-completion")
            sys.exit(1)
        
        loop = RalphLoop(vault_path)
        status = loop.check_completion_status(task_file)
        print(f"[OK] Completion Status:")
        print(json.dumps(status, indent=2))
        return

    # Get prompt (second argument)
    prompt = None
    max_iterations = 10
    task_file = None
    
    i = 2
    while i < len(sys.argv):
        if sys.argv[i] == '--max-iterations' and i + 1 < len(sys.argv):
            max_iterations = int(sys.argv[i + 1])
            i += 2
        elif sys.argv[i] == '--task-file' and i + 1 < len(sys.argv):
            task_file = sys.argv[i + 1]
            i += 2
        elif not prompt:
            prompt = sys.argv[i]
            i += 1
        else:
            i += 1
    
    if not prompt:
        print("[ERROR] Prompt required")
        sys.exit(1)

    try:
        loop = RalphLoop(vault_path, max_iterations=max_iterations)
        success = loop.start_loop(prompt, task_file)
        
        if success:
            print("\n✅ Task completed successfully!")
            sys.exit(0)
        else:
            print("\n❌ Task did not complete successfully")
            sys.exit(1)
            
    except Exception as e:
        print(f"[ERROR] {e}")
        logging.exception("Detailed error:")
        sys.exit(1)


if __name__ == "__main__":
    main()
