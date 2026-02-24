#!/usr/bin/env python3
"""
Long-Running Agent Harness for Opencode

This harness helps manage agents that work across multiple context windows.
Since opencode is interactive, this script provides guidance and utilities
for the human operator to run the appropriate prompts.

Based on Anthropic's research: 
https://www.anthropic.com/engineering/effective-harnesses-for-long-running-agents
"""

import os
import json
import subprocess
import sys
from datetime import datetime
from pathlib import Path
from typing import Optional
import argparse


class LongRunningAgentHarness:
    def __init__(self, project_dir: str = "."):
        self.project_dir = Path(project_dir).resolve()
        self.session_count = 0
        self.prompts_dir = self.project_dir / "prompts"
        self.feature_list_path = self.project_dir / "feature_list.json"
        self.progress_path = self.project_dir / "claude-progress.txt"
        self.init_script_path = self.project_dir / "scripts" / "init.sh"
        
    def load_prompt(self, prompt_name: str) -> str:
        """Load a prompt from the prompts directory."""
        prompt_path = self.prompts_dir / f"{prompt_name}.md"
        if not prompt_path.exists():
            raise FileNotFoundError(f"Prompt not found: {prompt_path}")
        with open(prompt_path, 'r') as f:
            return f.read()
    
    def check_initialized(self) -> bool:
        """Check if the project has been initialized."""
        return (
            self.feature_list_path.exists() and
            self.progress_path.exists() and
            self.init_script_path.exists()
        )
    
    def get_uncompleted_features(self) -> list:
        """Get list of features that haven't been completed yet."""
        if not self.feature_list_path.exists():
            return []
        
        with open(self.feature_list_path, 'r') as f:
            data = json.load(f)
        
        return [f for f in data.get('features', []) if not f.get('passes', False)]
    
    def get_completed_features(self) -> list:
        """Get list of completed features."""
        if not self.feature_list_path.exists():
            return []
        
        with open(self.feature_list_path, 'r') as f:
            data = json.load(f)
        
        return [f for f in data.get('features', []) if f.get('passes', False)]
    
    def update_feature_status(self, feature_id: str, passes: bool):
        """Update the status of a feature in the feature list."""
        if not self.feature_list_path.exists():
            print("Feature list not found!")
            return
        
        with open(self.feature_list_path, 'r') as f:
            data = json.load(f)
        
        for feature in data.get('features', []):
            if feature.get('id') == feature_id:
                feature['passes'] = passes
                break
        
        data['metadata']['last_updated'] = datetime.now().isoformat()
        completed = sum(1 for f in data.get('features', []) if f.get('passes', False))
        data['metadata']['completed_features'] = completed
        data['metadata']['total_features'] = len(data.get('features', []))
        
        with open(self.feature_list_path, 'w') as f:
            json.dump(data, f, indent=2)
        
        print(f"Updated feature {feature_id}: passes={passes}")
    
    def update_progress(self, message: str):
        """Append a message to the progress file."""
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        with open(self.progress_path, 'a') as f:
            f.write(f"[{timestamp}] {message}\n")
        print(f"Progress updated: {message}")
    
    def git_commit(self, message: str):
        """Commit changes to git."""
        try:
            subprocess.run(['git', 'add', '-A'], cwd=self.project_dir, check=True)
            subprocess.run(
                ['git', 'commit', '-m', message],
                cwd=self.project_dir,
                check=True,
                capture_output=True,
                text=True
            )
            print(f"✓ Committed: {message}")
        except subprocess.CalledProcessError as e:
            if "nothing to commit" in e.stderr:
                print("No changes to commit")
            else:
                print(f"Git commit warning: {e.stderr}")
    
    def print_status(self):
        """Print current project status."""
        print("=" * 50)
        print(f"Project: {self.project_dir}")
        print("=" * 50)
        
        if not self.check_initialized():
            print("\n⚠ Project not initialized yet!")
            print("Run with --init to set up the project scaffold.")
            return
        
        features = self.get_uncompleted_features()
        completed = self.get_completed_features()
        
        print(f"\n📊 Progress: {len(completed)}/{len(completed) + len(features)} features completed")
        
        if features:
            print(f"\n📋 Next features to implement:")
            for i, f in enumerate(features[:5]):
                print(f"  {i+1}. [{f.get('category')}] {f.get('description', 'N/A')[:60]}")
            if len(features) > 5:
                print(f"  ... and {len(features) - 5} more")
        
        # Show recent progress
        if self.progress_path.exists():
            print("\n📝 Recent progress:")
            with open(self.progress_path, 'r') as f:
                lines = f.readlines()
                for line in lines[-5:]:
                    print(f"  {line.strip()}")
        
        print("\n" + "=" * 50)
    
    def show_next_prompt(self):
        """Show the next prompt to use based on project state."""
        if not self.check_initialized():
            print("\n" + "=" * 60)
            print("INITIALIZER AGENT - First Session")
            print("=" * 60)
            print("\nRun: opencode")
            print("\nThen paste the following as your system prompt:\n")
            print(self.load_prompt("initializer"))
        else:
            self.session_count += 1
            features = self.get_uncompleted_features()
            
            print("\n" + "=" * 60)
            print(f"CODING AGENT - Session {self.session_count}")
            print("=" * 60)
            
            if features:
                print(f"\nNext feature to work on:")
                f = features[0]
                print(f"  [{f.get('category')}] {f.get('description')}")
                print(f"\nTest steps:")
                for step in f.get('steps', []):
                    print(f"  - {step}")
            
            print("\nRun: opencode")
            print("\nThen paste the following as your system prompt:\n")
            print(self.load_prompt("coding"))
            
            print("\n" + "-" * 60)
            print("Or use the quick command:")
            print(f"opencode --system 'prompts/coding.md'")


def main():
    parser = argparse.ArgumentParser(
        description="Long-Running Agent Harness for Opencode"
    )
    parser.add_argument(
        '--project-dir',
        default='.',
        help="Project directory"
    )
    parser.add_argument(
        '--init',
        action='store_true',
        help="Show initializer prompt (first session)"
    )
    parser.add_argument(
        '--next',
        action='store_true',
        help="Show coding agent prompt (next session)"
    )
    parser.add_argument(
        '--status',
        action='store_true',
        help="Show project status"
    )
    parser.add_argument(
        '--complete',
        metavar='FEATURE_ID',
        help="Mark a feature as complete"
    )
    parser.add_argument(
        '--fail',
        metavar='FEATURE_ID',
        help="Mark a feature as failed"
    )
    parser.add_argument(
        '--log',
        metavar='MESSAGE',
        help="Add progress message"
    )
    parser.add_argument(
        '--commit',
        metavar='MESSAGE',
        help="Commit changes to git"
    )
    parser.add_argument(
        '--server',
        choices=['start', 'stop', 'restart'],
        help="Manage development server"
    )
    
    args = parser.parse_args()
    
    harness = LongRunningAgentHarness(args.project_dir)
    
    if args.status:
        harness.print_status()
    elif args.init:
        harness.show_next_prompt()
    elif args.next:
        harness.show_next_prompt()
    elif args.complete:
        harness.update_feature_status(args.complete, True)
    elif args.fail:
        harness.update_feature_status(args.fail, False)
    elif args.log:
        harness.update_progress(args.log)
    elif args.commit:
        harness.git_commit(args.commit)
    elif args.server:
        init_script = harness.init_script_path
        if init_script.exists():
            subprocess.run([str(init_script), args.server])
        else:
            print("init.sh not found!")
    else:
        # Default: show status
        harness.print_status()
        print("\nUsage examples:")
        print("  python harness.py --status          # Show project status")
        print("  python harness.py --init            # Show initializer prompt")
        print("  python harness.py --next             # Show next coding prompt")
        print("  python harness.py --complete 001    # Mark feature complete")
        print("  python harness.py --log 'message'   # Add progress log")
        print("  python harness.py --commit 'msg'    # Commit changes")
        print("  python harness.py --server start    # Start dev server")


if __name__ == '__main__':
    main()
