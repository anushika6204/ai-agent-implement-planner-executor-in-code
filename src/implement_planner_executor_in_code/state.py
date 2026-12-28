from dataclasses import dataclass, field
from .contract import Checkpoint, Status
@dataclass
class RunState:
    correlation_id: str
    checkpoints: list[Checkpoint] = field(default_factory=list)
    terminal: Status | None = None
    def add(self, checkpoint: Checkpoint) -> None:
        if self.terminal is not None: raise RuntimeError("cannot mutate terminal state")
        if checkpoint.index != len(self.checkpoints): raise RuntimeError("checkpoint index must be contiguous")
        self.checkpoints.append(checkpoint)
        if checkpoint.status is not Status.COMPLETE: self.terminal = checkpoint.status
    def finish(self, status: Status) -> None:
        if self.terminal is not None: raise RuntimeError("terminal state already set")
        self.terminal = status
