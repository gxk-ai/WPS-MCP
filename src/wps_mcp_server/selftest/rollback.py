"""
Rollback manager for WPS MCP Server self-test.

Manages snapshots and rollback operations.
"""

import os
import shutil
import json
import logging
from pathlib import Path
from datetime import datetime
from typing import List, Dict, Optional

logger = logging.getLogger(__name__)


class RollbackManager:
    """Manager for code snapshots and rollback operations."""

    def __init__(self, backup_dir: str = ".rollback"):
        """Initialize rollback manager."""
        self.backup_dir = Path(backup_dir)
        self.backup_dir.mkdir(exist_ok=True)
        self.snapshots_file = self.backup_dir / "snapshots.json"
        self.snapshots: List[Dict] = self._load_snapshots()

    def _load_snapshots(self) -> List[Dict]:
        """Load snapshots from file."""
        if self.snapshots_file.exists():
            try:
                with open(self.snapshots_file, "r") as f:
                    return json.load(f)
            except Exception:
                return []
        return []

    def _save_snapshots(self) -> None:
        """Save snapshots to file."""
        with open(self.snapshots_file, "w") as f:
            json.dump(self.snapshots, f, indent=2)

    def create_snapshot(self, phase: int, step: int = 0, description: str = "") -> str:
        """
        Create a snapshot before executing a step.

        Args:
            phase: Phase number
            step: Step number within phase
            description: Optional description

        Returns:
            Snapshot name
        """
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        snapshot_name = f"phase{phase}_step{step}_{timestamp}"

        snapshot_path = self.backup_dir / snapshot_name
        snapshot_path.mkdir(exist_ok=True)

        # Backup source code
        src_path = Path("src/wps_mcp_server")
        if src_path.exists():
            backup_src = snapshot_path / "code"
            shutil.copytree(src_path, backup_src)

        # Record snapshot info
        snapshot_info = {
            "name": snapshot_name,
            "phase": phase,
            "step": step,
            "timestamp": timestamp,
            "description": description,
            "created": datetime.now().isoformat(),
        }

        self.snapshots.append(snapshot_info)
        self._save_snapshots()

        logger.info(f"Created snapshot: {snapshot_name}")
        return snapshot_name

    def rollback_to(self, snapshot_name: str) -> bool:
        """
        Rollback to a specific snapshot.

        Args:
            snapshot_name: Name of snapshot to rollback to

        Returns:
            True if successful
        """
        snapshot_path = self.backup_dir / snapshot_name / "code"

        if not snapshot_path.exists():
            logger.error(f"Snapshot not found: {snapshot_name}")
            return False

        try:
            # Delete current code
            src_path = Path("src/wps_mcp_server")
            if src_path.exists():
                shutil.rmtree(src_path)

            # Restore from snapshot
            shutil.copytree(snapshot_path, src_path)

            logger.info(f"Rolled back to: {snapshot_name}")
            return True

        except Exception as e:
            logger.error(f"Rollback failed: {e}")
            return False

    def rollback_last(self) -> bool:
        """Rollback to the most recent snapshot."""
        if not self.snapshots:
            logger.warning("No snapshots available")
            return False

        last_snapshot = self.snapshots[-1]["name"]
        return self.rollback_to(last_snapshot)

    def rollback_phase(self, phase: int) -> bool:
        """Rollback to the last snapshot of a phase."""
        phase_snapshots = [s for s in self.snapshots if s["phase"] == phase]

        if not phase_snapshots:
            logger.warning(f"No snapshots for phase {phase}")
            return False

        last_phase_snapshot = phase_snapshots[-1]["name"]
        return self.rollback_to(last_phase_snapshot)

    def list_snapshots(self) -> List[Dict]:
        """List all snapshots."""
        return self.snapshots

    def get_snapshot(self, snapshot_name: str) -> Optional[Dict]:
        """Get snapshot info by name."""
        for snapshot in self.snapshots:
            if snapshot["name"] == snapshot_name:
                return snapshot
        return None

    def cleanup(self, keep_last: int = 5) -> None:
        """Clean up old snapshots, keeping the most recent ones."""
        if len(self.snapshots) <= keep_last:
            return

        # Remove old snapshots
        for snapshot in self.snapshots[:-keep_last]:
            snapshot_path = self.backup_dir / snapshot["name"]
            if snapshot_path.exists():
                shutil.rmtree(snapshot_path)
                logger.info(f"Removed snapshot: {snapshot['name']}")

        # Update snapshots list
        self.snapshots = self.snapshots[-keep_last:]
        self._save_snapshots()

        logger.info(f"Cleaned up, keeping {keep_last} snapshots")

    def clear_all(self) -> None:
        """Clear all snapshots."""
        for snapshot in self.snapshots:
            snapshot_path = self.backup_dir / snapshot["name"]
            if snapshot_path.exists():
                shutil.rmtree(snapshot_path)

        self.snapshots.clear()
        self._save_snapshots()

        logger.info("All snapshots cleared")