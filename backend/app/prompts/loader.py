"""Prompt template loader for agents and skills."""

from pathlib import Path
from typing import Any

import yaml
from jinja2 import Environment, BaseLoader, TemplateError
from pydantic import BaseModel


class AgentDefinition(BaseModel):
    """Definition of an agent loaded from YAML."""

    id: str
    name: str
    description: str
    system_prompt: str
    model_preference: str | None = None
    temperature: float = 0.7
    skills: list[str] = []
    checkpoint_triggers: list[str] = []


class SkillDefinition(BaseModel):
    """Definition of a skill loaded from YAML."""

    id: str
    name: str
    description: str
    prompts: dict[str, dict[str, Any]] = {}


class PromptLoader:
    """Loads and renders prompt templates from YAML files."""

    def __init__(self, prompts_dir: Path):
        self.prompts_dir = prompts_dir
        self.jinja_env = Environment(loader=BaseLoader())
        self._agent_cache: dict[str, AgentDefinition] = {}
        self._skill_cache: dict[str, SkillDefinition] = {}

    def load_agent(self, agent_id: str) -> AgentDefinition:
        """Load an agent definition from YAML."""
        if agent_id in self._agent_cache:
            return self._agent_cache[agent_id]

        path = self.prompts_dir / "agents" / f"{agent_id}.yaml"
        if not path.exists():
            raise FileNotFoundError(f"Agent definition not found: {agent_id}")

        with open(path) as f:
            data = yaml.safe_load(f)

        agent = AgentDefinition(**data)
        self._agent_cache[agent_id] = agent
        return agent

    def load_skill(self, skill_id: str) -> SkillDefinition:
        """Load a skill definition from YAML."""
        if skill_id in self._skill_cache:
            return self._skill_cache[skill_id]

        path = self.prompts_dir / "skills" / f"{skill_id}.yaml"
        if not path.exists():
            raise FileNotFoundError(f"Skill definition not found: {skill_id}")

        with open(path) as f:
            data = yaml.safe_load(f)

        skill = SkillDefinition(**data)
        self._skill_cache[skill_id] = skill
        return skill

    def list_agents(self) -> list[str]:
        """List all available agent IDs."""
        agents_dir = self.prompts_dir / "agents"
        if not agents_dir.exists():
            return []
        return [p.stem for p in agents_dir.glob("*.yaml")]

    def list_skills(self) -> list[str]:
        """List all available skill IDs."""
        skills_dir = self.prompts_dir / "skills"
        if not skills_dir.exists():
            return []
        return [p.stem for p in skills_dir.glob("*.yaml")]

    def render_template(self, template_str: str, variables: dict[str, Any]) -> str:
        """Render a Jinja2 template string with variables."""
        try:
            template = self.jinja_env.from_string(template_str)
            return template.render(**variables)
        except TemplateError as e:
            raise ValueError(f"Template rendering error: {e}")

    def render_agent_prompt(
        self, agent_id: str, variables: dict[str, Any] | None = None
    ) -> str:
        """Load an agent and render its system prompt with variables."""
        agent = self.load_agent(agent_id)
        if variables:
            return self.render_template(agent.system_prompt, variables)
        return agent.system_prompt

    def reload_all(self) -> None:
        """Clear caches to force reload of all templates."""
        self._agent_cache.clear()
        self._skill_cache.clear()


# Global loader instance
_loader: PromptLoader | None = None


def get_prompt_loader() -> PromptLoader:
    """Get the global prompt loader instance."""
    global _loader
    if _loader is None:
        from app.config import settings
        _loader = PromptLoader(settings.prompts_dir)
    return _loader
