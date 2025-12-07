"""Configuration loading from YAML file."""

import os
from pathlib import Path
from typing import List, Literal

import yaml
from pydantic import BaseModel


class ModelConfig(BaseModel):
    """Model configuration."""
    id: str
    name: str
    openrouter_id: str


class QuestionConfig(BaseModel):
    """Question configuration."""
    id: str
    title: str
    type: Literal["code", "text"]
    prompt: str


class AppConfig(BaseModel):
    """Application configuration."""
    models: List[ModelConfig]
    questions: List[QuestionConfig]


def load_config(config_path: str = None) -> AppConfig:
    """Load configuration from YAML file."""
    if config_path is None:
        config_path = Path(__file__).parent / "questions.yaml"
    
    with open(config_path, "r", encoding="utf-8") as f:
        data = yaml.safe_load(f)
    
    return AppConfig(**data)


# Global config instance
_config: AppConfig = None


def get_config() -> AppConfig:
    """Get the global configuration instance."""
    global _config
    if _config is None:
        _config = load_config()
    return _config


def reload_config() -> AppConfig:
    """Reload configuration from file."""
    global _config
    _config = load_config()
    return _config

