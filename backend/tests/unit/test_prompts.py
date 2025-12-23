"""Unit tests for prompt template loader."""

import pytest
from pathlib import Path
import tempfile
import yaml

from app.prompts.loader import PromptLoader, AgentDefinition, SkillDefinition


@pytest.fixture
def temp_prompts_dir():
    """Create a temporary prompts directory with test files."""
    with tempfile.TemporaryDirectory() as tmpdir:
        prompts_dir = Path(tmpdir)

        # Create agents directory
        agents_dir = prompts_dir / "agents"
        agents_dir.mkdir()

        # Create a test agent
        agent_data = {
            "id": "test_agent",
            "name": "Test Agent",
            "description": "A test agent",
            "system_prompt": "You are a test agent. Context: {{ context }}",
            "model_preference": "test-model",
            "temperature": 0.5,
            "skills": ["skill1", "skill2"],
            "checkpoint_triggers": ["trigger1"],
        }
        with open(agents_dir / "test_agent.yaml", "w") as f:
            yaml.dump(agent_data, f)

        # Create skills directory
        skills_dir = prompts_dir / "skills"
        skills_dir.mkdir()

        # Create a test skill
        skill_data = {
            "id": "test_skill",
            "name": "Test Skill",
            "description": "A test skill",
            "prompts": {
                "template1": {
                    "template": "Do something with {{ input }}",
                    "variables": ["input"],
                }
            },
        }
        with open(skills_dir / "test_skill.yaml", "w") as f:
            yaml.dump(skill_data, f)

        yield prompts_dir


class TestPromptLoader:
    def test_load_agent(self, temp_prompts_dir):
        loader = PromptLoader(temp_prompts_dir)
        agent = loader.load_agent("test_agent")

        assert agent.id == "test_agent"
        assert agent.name == "Test Agent"
        assert agent.description == "A test agent"
        assert agent.model_preference == "test-model"
        assert agent.temperature == 0.5
        assert "skill1" in agent.skills
        assert "trigger1" in agent.checkpoint_triggers

    def test_load_agent_not_found(self, temp_prompts_dir):
        loader = PromptLoader(temp_prompts_dir)
        with pytest.raises(FileNotFoundError):
            loader.load_agent("nonexistent")

    def test_load_agent_caching(self, temp_prompts_dir):
        loader = PromptLoader(temp_prompts_dir)
        agent1 = loader.load_agent("test_agent")
        agent2 = loader.load_agent("test_agent")
        assert agent1 is agent2  # Same cached instance

    def test_load_skill(self, temp_prompts_dir):
        loader = PromptLoader(temp_prompts_dir)
        skill = loader.load_skill("test_skill")

        assert skill.id == "test_skill"
        assert skill.name == "Test Skill"
        assert "template1" in skill.prompts

    def test_load_skill_not_found(self, temp_prompts_dir):
        loader = PromptLoader(temp_prompts_dir)
        with pytest.raises(FileNotFoundError):
            loader.load_skill("nonexistent")

    def test_list_agents(self, temp_prompts_dir):
        loader = PromptLoader(temp_prompts_dir)
        agents = loader.list_agents()
        assert "test_agent" in agents

    def test_list_skills(self, temp_prompts_dir):
        loader = PromptLoader(temp_prompts_dir)
        skills = loader.list_skills()
        assert "test_skill" in skills

    def test_render_template(self, temp_prompts_dir):
        loader = PromptLoader(temp_prompts_dir)
        result = loader.render_template(
            "Hello {{ name }}, you are {{ role }}.",
            {"name": "Alice", "role": "a researcher"},
        )
        assert result == "Hello Alice, you are a researcher."

    def test_render_template_error(self, temp_prompts_dir):
        loader = PromptLoader(temp_prompts_dir)
        with pytest.raises(ValueError, match="Template rendering error"):
            loader.render_template("{{ undefined_filter | bad_filter }}", {})

    def test_render_agent_prompt(self, temp_prompts_dir):
        loader = PromptLoader(temp_prompts_dir)
        result = loader.render_agent_prompt(
            "test_agent",
            {"context": "testing context"},
        )
        assert "testing context" in result

    def test_reload_all(self, temp_prompts_dir):
        loader = PromptLoader(temp_prompts_dir)
        agent1 = loader.load_agent("test_agent")
        loader.reload_all()
        agent2 = loader.load_agent("test_agent")
        assert agent1 is not agent2  # Different instances after reload


class TestAgentDefinition:
    def test_default_values(self):
        agent = AgentDefinition(
            id="test",
            name="Test",
            description="Test agent",
            system_prompt="You are a test.",
        )
        assert agent.temperature == 0.7
        assert agent.skills == []
        assert agent.checkpoint_triggers == []
        assert agent.model_preference is None


class TestSkillDefinition:
    def test_default_values(self):
        skill = SkillDefinition(
            id="test",
            name="Test",
            description="Test skill",
        )
        assert skill.prompts == {}
