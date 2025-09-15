"""
Advanced AI Agent Orchestra
A powerful orchestration system for managing multiple AI agents without requiring paid API keys.
"""

__version__ = "2.0.0"
__author__ = "AI Orchestra Team"

from .core.orchestrator import Orchestrator
from .core.agent import AIAgent
from .core.model_manager import ModelManager
from .providers import *

__all__ = [
    "Orchestrator",
    "AIAgent", 
    "ModelManager"
]