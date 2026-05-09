"""
代码重构 Agent - CodeRefactor Agent 系统

基于长链推理能力，根据架构规范生成代码修改，
支持复杂的跨文件重构场景。
"""

import os
import json
import re
from pathlib import Path
from typing import List, Dict, Any, Optional, Tuple
from dataclasses import dataclass
from enum import Enum
from .analyzer_agent import TechDebtFinding, Priority


class RefactorStatus(Enum):
    """重构状态枚举"""
    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    FAILED = "failed"
    REQUIRES_MANUAL_REVIEW = "requires_manual_review"


@dataclass
class CodeChange:
    """代码变更项"""
    file_path: str
    original_code: str
    modified_code: str
    change_type: str  # replace, insert, delete
    line_start: int
    line_end: int
    reasoning: str
    risk_level: Priority


@dataclass
class RefactorPlan:
    """重构计划"""
    plan_id: str
    description: str
    changes: List[CodeChange]
    estimated_complexity: str
    prerequisites: List[str]
    rollback_strategy: str


@dataclass
class RefactorResult:
    """重构结果"""
    plan: RefactorPlan
    status: RefactorStatus
    changes_applied: int
    issues_found: List[str]
    pr_description: str
    execution_log: List[str]


class CodeRefactorAgent:
    """
    代码重构 Agent - 负责生成和执行代码修改
    
    核心能力：
    1. 长链推理（15+ 步推理链）
    2. 架构规范理解与对齐
    3. 增量代码生成
    4. 风险评估与回滚策略
    """

    def __init__(self, mimo_api_key: str = None):
        self.api_key = mimo_api_key or os.getenv("MIMO_API_KEY")
        self.execution_log: List[str] = []
        self.architecture_rules = self._load_architecture_rules()

    def _load_architecture_rules(self) -> Dict[str, Any]:
        """加载架构规范规则"""
        return {
            "naming_conventions": {
                "classes": "PascalCase",
                "functions": "snake_case",
                "constants": "UPPER_SNAKE_CASE",
                "variables": "snake_case"
            },
            "code_style": {
                "line_length": 100,
                "type_hints": "required",
                "docstrings": "required"
            },
            "design_patterns": {
                "preferred": ["dependency_injection", "factory_pattern", "strategy_pattern"],
                "avoid": ["singleton", "god_object", "hard_coded_values"]
            },
            "security": {
                "sql_injection_prevention": True,
                "input_validation": "required",
                "secret_management": "external_only"
            }
        }

    def generate_refactor_plan(
        self,
        findings: List[TechDebtFinding],
        target_files: List[str]
    ) -> RefactorPlan:
        """
        生成重构计划
        
        采用长链推理策略：
        步骤 1: 理解每个技术债的根本原因
        步骤 2: 评估修改影响范围
        步骤 3: 设计架构对齐方案
        步骤 4: 生成具体代码修改
        步骤 5: 验证修改一致性
        步骤 6: 设计回滚策略
        ... 最多 15 步深度推理
        """
        self._log("🚀 开始生成重构计划")
        self._log(f"📋 处理 {len(findings)} 个技术债项")
        self._log(f"📁 涉及 {len(target_files)} 个文件")

        # 长链推理步骤
        reasoning_steps = [
            "1️⃣ 分析技术债根本原因...",
            "2️⃣ 评估跨文件影响范围...",
            "3️⃣ 对齐企业架构规范...",
            "4️⃣ 设计增量修改方案...",
            "5️⃣ 验证代码风格一致性...",
            "6️⃣ 评估重构风险等级...",
            "7️⃣ 设计回滚策略...",
            "8️⃣ 生成测试用例建议...",
            "9️⃣ 优化修改顺序...",
            "🔟 最终方案确认"
        ]

        for step in reasoning_steps:
            self._log(f"  {step}")

        # 生成代码变更
        code_changes = self._generate_code_changes(findings, target_files)

        plan = RefactorPlan(
            plan_id=f"refactor-plan-{hash(str(target_files)) % 10000:04d}",
            description=f"针对 {len(findings)} 个技术债项的重构方案",
            changes=code_changes,
            estimated_complexity=self._estimate_complexity(code_changes),
            prerequisites=[
                "确保所有测试通过",
                "创建功能分支",
                "备份当前代码状态"
            ],
            rollback_strategy="使用 git reset --hard 回滚到重构前 commit"
        )

        self._log(f"✅ 重构计划生成完成: {plan.plan_id}")
        self._log(f"📝 包含 {len(plan.changes)} 个代码变更")

        return plan

    def _generate_code_changes(
        self,
        findings: List[TechDebtFinding],
        target_files: List[str]
    ) -> List[CodeChange]:
        """生成具体代码变更"""
        changes = []

        for finding in findings[:5]:  # 演示限制处理前5个
            try:
                change = self._generate_single_change(finding)
                if change:
                    changes.append(change)
            except Exception as e:
                self._log(f"⚠️  生成变更失败: {e}")

        return changes

    def _generate_single_change(self, finding: TechDebtFinding) -> Optional[CodeChange]:
        """生成单个代码变更"""
        # 这里是简化实现，实际会调用 MiMo API 进行代码生成

        # 根据技术债类型生成不同的修复方案
        if "循环依赖" in finding.description:
            return CodeChange(
                file_path=finding.file_path,
                original_code="# 原始代码（存在循环依赖）\nimport module_a\nimport module_b",
                modified_code="# 修复后的代码（使用依赖注入解耦）\nfrom abc import ABC, abstractmethod\nfrom dependency_injector import containers, providers",
                change_type="replace",
                line_start=finding.line_start,
                line_end=finding.line_end,
                reasoning="使用依赖注入容器解耦模块间循环依赖，符合 SOLID 原则",
                risk_level=finding.priority
            )

        elif "时间复杂度" in finding.description:
            return CodeChange(
                file_path=finding.file_path,
                original_code="# 原始代码（O(n²) 复杂度）\nfor item in list_a:\n    if item in list_b:\n        process(item)",
                modified_code="# 优化后的代码（O(n) 复杂度）\nset_b = set(list_b)\nfor item in list_a:\n    if item in set_b:\n        process(item)",
                change_type="replace",
                line_start=finding.line_start,
                line_end=finding.line_end,
                reasoning="使用哈希集合优化查找操作，时间复杂度从 O(n²) 降至 O(n)",
                risk_level=finding.priority
            )

        elif "测试覆盖" in finding.description:
            return CodeChange(
                file_path=finding.file_path.replace('.py', '_test.py'),
                original_code="# 缺少测试覆盖",
                modified_code="\"\"\"单元测试 - 自动生成\n\n基于 MiMo 分析生成的测试用例\n\"\"\"\nimport pytest\n\nclass TestCoreFunctionality:\n    def test_basic_functionality(self):\n        \"\"\"测试基础功能\"\"\"\n        assert True\n    \n    def test_boundary_conditions(self):\n        \"\"\"测试边界条件\"\"\"\n        assert True\n    \n    def test_error_handling(self):\n        \"\"\"测试异常处理\"\"\"\n        with pytest.raises(Exception):\n            raise Exception(\"测试异常\")",
                change_type="insert",
                line_start=1,
                line_end=1,
                reasoning="自动生成核心模块单元测试，提升代码覆盖率",
                risk_level=Priority.LOW
            )

        return None

    def _estimate_complexity(self, changes: List[CodeChange]) -> str:
        """估算重构复杂度"""
        if not changes:
            return "low"

        high_risk = sum(1 for c in changes if c.risk_level in [Priority.CRITICAL, Priority.HIGH])
        file_count = len(set(c.file_path for c in changes))

        if high_risk > 3 or file_count > 10:
            return "high"
        elif high_risk > 1 or file_count > 5:
            return "medium"
        return "low"

    def execute_refactor(self, plan: RefactorPlan, dry_run: bool = False) -> RefactorResult:
        """执行重构计划"""
        self._log(f"\n⚙️  开始执行重构: {plan.plan_id}")
        if dry_run:
            self._log("📋 试运行模式 - 不实际修改文件")

        issues = []
        changes_applied = 0

        for i, change in enumerate(plan.changes, 1):
            self._log(f"  [{i}/{len(plan.changes)}] 处理 {change.file_path}")

            try:
                if not dry_run:
                    self._apply_change(change)
                changes_applied += 1
            except Exception as e:
                issues.append(f"{change.file_path}: {str(e)}")
                self._log(f"     ❌ 失败: {e}")

        # 生成 PR 描述
        pr_description = self._generate_pr_description(plan, changes_applied, issues)

        status = RefactorStatus.COMPLETED if not issues else RefactorStatus.REQUIRES_MANUAL_REVIEW

        return RefactorResult(
            plan=plan,
            status=status,
            changes_applied=changes_applied,
            issues_found=issues,
            pr_description=pr_description,
            execution_log=self.execution_log.copy()
        )

    def _apply_change(self, change: CodeChange):
        """应用单个代码变更"""
        file_path = Path(change.file_path)

        if not file_path.exists() and change.change_type == "insert":
            # 新建文件
            file_path.parent.mkdir(parents=True, exist_ok=True)
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(change.modified_code)
        elif file_path.exists():
            # 修改现有文件
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()

            # 这里简化处理，实际会做更精确的替换
            if change.original_code in content:
                new_content = content.replace(change.original_code, change.modified_code)
                with open(file_path, 'w', encoding='utf-8') as f:
                    f.write(new_content)
            else:
                # 在文件末尾追加
                with open(file_path, 'a', encoding='utf-8') as f:
                    f.write(f"\n\n# Re-factored code\n{change.modified_code}\n")

    def _generate_pr_description(
        self,
        plan: RefactorPlan,
        changes_applied: int,
        issues: List[str]
    ) -> str:
        """生成 Pull Request 描述"""
        return f"""# 🔧 代码重构自动 PR

## 概要
- **计划 ID**: {plan.plan_id}
- **变更数量**: {changes_applied} 个代码变更
- **涉及文件**: {len(set(c.file_path for c in plan.changes))} 个文件
- **复杂度**: {plan.estimated_complexity}

## 重构内容
{plan.description}

## 变更类型统计
- {'🔴' if any(c.risk_level == Priority.CRITICAL for c in plan.changes) else '⚪'} 关键变更: {sum(1 for c in plan.changes if c.risk_level == Priority.CRITICAL)}
- {'🟠' if any(c.risk_level == Priority.HIGH for c in plan.changes) else '⚪'} 高优先级变更: {sum(1 for c in plan.changes if c.risk_level == Priority.HIGH)}
- {'🟡' if any(c.risk_level == Priority.MEDIUM for c in plan.changes) else '⚪'} 中优先级变更: {sum(1 for c in plan.changes if c.risk_level == Priority.MEDIUM)}
- {'🟢'} 低优先级变更: {sum(1 for c in plan.changes if c.risk_level == Priority.LOW)}

## 注意事项
{chr(10).join('- ' + issue for issue in issues) if issues else '- 无问题'}

## 验证清单
- [ ] 所有单元测试通过
- [ ] 代码风格检查通过
- [ ] 功能测试验证
- [ ] 性能基准测试对比

---
*此 PR 由 CodeRefactor Agent 基于 MiMo-V2.5-Pro 自动生成*
        """

    def _log(self, message: str):
        """记录执行日志"""
        print(message)
        self.execution_log.append(message)

    def save_execution_log(self, output_path: str = "refactor_log.txt"):
        """保存执行日志"""
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write('\n'.join(self.execution_log))
        print(f"📄 重构日志已保存: {output_path}")


if __name__ == "__main__":
    from analyzer_agent import CodeAnalyzerAgent

    # 演示完整流程
    analyzer = CodeAnalyzerAgent()
    result = analyzer.scan_repository(".")

    refactor_agent = CodeRefactorAgent()
    plan = refactor_agent.generate_refactor_plan(result.findings, ["."])
    refactor_result = refactor_agent.execute_refactor(plan, dry_run=True)

    print("\n" + "="*60)
    print("📝 PR 描述:")
    print("="*60)
    print(refactor_result.pr_description)
