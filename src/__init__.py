"""
CodeRefactor Agent - 智能代码重构系统


架构：
- CodeAnalyzerAgent: 代码扫描与技术债识别
- CodeRefactorAgent: 长链推理代码重构
- ValidatorAgent: 自动测试与验证
- Orchestrator: 工作流调度与协调

技术栈：
- Agent 框架: OpenClaw + LangChain
- 核心模型: MiMo-V2.5-Pro (100万上下文)
- 开发工具: Cursor IDE + Claude Code
"""

__version__ = "1.0.0"
__author__ = "MiMo Orbit Applicant"
__description__ = "企业级智能代码重构多 Agent 系统"

from .analyzer_agent import CodeAnalyzerAgent, TechDebtFinding, Priority
from .refactor_agent import CodeRefactorAgent, RefactorPlan, RefactorResult
from .validator_agent import ValidatorAgent, TestCase, ValidationResult
from .orchestrator import OrchestratorAgent, WorkflowMetrics

__all__ = [
    "CodeAnalyzerAgent",
    "TechDebtFinding",
    "Priority",
    "CodeRefactorAgent",
    "RefactorPlan",
    "RefactorResult",
    "ValidatorAgent",
    "TestCase",
    "ValidationResult",
    "OrchestratorAgent",
    "WorkflowMetrics",
]
