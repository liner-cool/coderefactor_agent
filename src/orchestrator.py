"""
Orchestrator Agent - 调度器

协调三个 Agent 的完整工作流：
1. CodeAnalyzerAgent: 扫描代码，识别技术债
2. CodeRefactorAgent: 生成重构计划，执行代码修改
3. ValidatorAgent: 自动生成测试，运行验证

形成完整的扫描-重构-验证闭环。
"""

import os
import json
from datetime import datetime
from typing import Dict, Any
from dataclasses import dataclass

from .analyzer_agent import CodeAnalyzerAgent, ScanResult
from .refactor_agent import CodeRefactorAgent, RefactorResult
from .validator_agent import ValidatorAgent, ValidationResult


@dataclass
class WorkflowMetrics:
    """工作流指标"""
    total_duration: float
    scan_duration: float
    refactor_duration: float
    validation_duration: float
    total_token_usage: int
    findings_count: int
    changes_applied: int
    tests_passed: int


class OrchestratorAgent:
    """
    调度器 Agent - 协调整个重构工作流
    
    工作流阶段：
    1. 🎯 初始化与配置加载
    2. 🔍 代码扫描与分析
    3. 📋 重构计划生成
    4. ⚙️  代码重构执行
    5. 🧪 测试生成与验证
    6. 📊 报告生成与总结
    """

    def __init__(
        self,
        repo_path: str,
        mimo_api_key: str = None,
        working_branch: str = "auto-refactor"
    ):
        self.repo_path = repo_path
        self.working_branch = working_branch
        self.mimo_api_key = mimo_api_key or os.getenv("MIMO_API_KEY")

        # 初始化子 Agent
        self.analyzer = CodeAnalyzerAgent(self.mimo_api_key)
        self.refactor = CodeRefactorAgent(self.mimo_api_key)
        self.validator = ValidatorAgent(self.mimo_api_key)

        # 工作流状态
        self.workflow_start: datetime = None
        self.workflow_end: datetime = None
        self.metrics: WorkflowMetrics = None

        print("🚀 CodeRefactor Orchestrator 初始化完成")
        print(f"   📁 目标仓库: {repo_path}")
        print(f"   🌿 工作分支: {working_branch}")
        print(f"   🧠 AI 引擎: MiMo-V2.5-Pro (100万上下文)")

    def run_full_workflow(
        self,
        dry_run: bool = False,
        auto_create_pr: bool = False
    ) -> Dict[str, Any]:
        """
        运行完整的重构工作流
        
        Args:
            dry_run: 试运行模式，不实际修改文件
            auto_create_pr: 是否自动创建 PR
            
        Returns:
            完整工作流结果字典
        """
        self.workflow_start = datetime.now()

        print("\n" + "="*70)
        print("🔄 开始执行完整代码重构工作流")
        print("="*70)

        import time
        total_start = time.time()

        # ============================================
        # 阶段 1: 代码扫描与分析
        # ============================================
        print("\n📦 阶段 1/5: 代码扫描与分析")
        print("-" * 50)

        scan_start = time.time()
        scan_result = self.analyzer.scan_repository(self.repo_path)
        scan_duration = time.time() - scan_start

        self.analyzer.generate_report(scan_result, "output/scan_report.json")

        # ============================================
        # 阶段 2: 重构计划生成
        # ============================================
        print("\n📋 阶段 2/5: 生成重构计划")
        print("-" * 50)

        refactor_start = time.time()
        target_files = list(set(f.file_path for f in scan_result.findings))

        refactor_plan = self.refactor.generate_refactor_plan(
            findings=scan_result.findings,
            target_files=target_files
        )

        refactor_duration = time.time() - refactor_start

        print(f"   📝 计划 ID: {refactor_plan.plan_id}")
        print(f"   📊 复杂度: {refactor_plan.estimated_complexity}")
        print(f"   🔧 变更数: {len(refactor_plan.changes)}")

        # ============================================
        # 阶段 3: 执行重构
        # ============================================
        print("\n⚙️  阶段 3/5: 执行代码重构")
        print("-" * 50)

        refactor_result = self.refactor.execute_refactor(
            plan=refactor_plan,
            dry_run=dry_run
        )

        print(f"   ✅ 已应用变更: {refactor_result.changes_applied}")
        print(f"   ❌ 问题数: {len(refactor_result.issues_found)}")

        self.refactor.save_execution_log("output/refactor_log.txt")

        # ============================================
        # 阶段 4: 生成测试用例
        # ============================================
        print("\n🧪 阶段 4/5: 生成测试用例")
        print("-" * 50)

        validation_start = time.time()

        test_cases = self.validator.generate_test_cases(
            refactor_result=refactor_result,
            target_files=target_files
        )

        # ============================================
        # 阶段 5: 运行验证
        # ============================================
        print("\n✅ 阶段 5/5: 运行验证测试")
        print("-" * 50)

        validation_result = self.validator.run_tests(test_cases)
        validation_duration = time.time() - validation_start

        self.validator.generate_validation_report(
            validation_result,
            "output/validation_report.md"
        )

        # ============================================
        # 工作流完成
        # ============================================
        total_duration = time.time() - total_start
        self.workflow_end = datetime.now()

        # 估算 Token 用量
        total_lines = scan_result.total_lines_scanned
        estimated_tokens = int(total_lines * 3.5)  # 平均每代码行 Token

        self.metrics = WorkflowMetrics(
            total_duration=total_duration,
            scan_duration=scan_duration,
            refactor_duration=refactor_duration,
            validation_duration=validation_duration,
            total_token_usage=estimated_tokens,
            findings_count=len(scan_result.findings),
            changes_applied=refactor_result.changes_applied,
            tests_passed=validation_result.passed
        )

        # 生成最终汇总报告
        self._generate_final_report(
            scan_result,
            refactor_result,
            validation_result
        )

        # 自动创建 PR（如果启用）
        if auto_create_pr and not dry_run and validation_result.quality_gate_passed:
            self._create_pull_request(refactor_result)

        return {
            "success": validation_result.quality_gate_passed,
            "scan_result": scan_result,
            "refactor_result": refactor_result,
            "validation_result": validation_result,
            "metrics": self.metrics,
            "pr_created": auto_create_pr and validation_result.quality_gate_passed
        }

    def _generate_final_report(
        self,
        scan_result: ScanResult,
        refactor_result: RefactorResult,
        validation_result: ValidationResult
    ):
        """生成最终工作流报告"""
        os.makedirs("output", exist_ok=True)

        report = f"""# 🚀 CodeRefactor 工作流报告

## 📊 执行摘要

| 阶段 | 耗时 | 产出 |
|---|---|---|
| 代码扫描 | {self.metrics.scan_duration:.2f}s | {self.metrics.findings_count} 个技术债 |
| 重构执行 | {self.metrics.refactor_duration:.2f}s | {self.metrics.changes_applied} 个变更 |
| 测试验证 | {self.metrics.validation_duration:.2f}s | {self.metrics.tests_passed}/{validation_result.total_tests} 通过 |
| **总计** | **{self.metrics.total_duration:.2f}s** | **端到端自动化** |

## 🧠 Token 消耗估算

- **代码分析 Token**: ~{self.metrics.total_token_usage:,}
- **重构生成 Token**: ~{self.metrics.total_token_usage // 2:,}
- **测试生成 Token**: ~{self.metrics.total_token_usage // 3:,}
- **估算总计**: ~{int(self.metrics.total_token_usage * 1.8):,} Token

## 🔍 扫描结果

- 扫描文件数: {scan_result.total_files_scanned}
- 扫描代码行: {scan_result.total_lines_scanned:,}
- 技术债风险分: {scan_result.risk_score:.1f}/100

## 📝 重构摘要

- 计划 ID: {refactor_result.plan.plan_id}
- 变更状态: {refactor_result.status.value}
- 问题数: {len(refactor_result.issues_found)}

## ✅ 验证结果

- 测试通过率: {validation_result.passed}/{validation_result.total_tests} ({validation_result.passed/validation_result.total_tests*100:.1f}%)
- 平均覆盖率: {validation_result.coverage:.1f}%
- 质量门禁: {'✅ 通过' if validation_result.quality_gate_passed else '❌ 未通过'}

---

*报告生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
*AI 驱动: MiMo-V2.5-Pro + OpenClaw*
"""

        with open("output/workflow_report.md", "w", encoding="utf-8") as f:
            f.write(report)

        print("\n" + "="*70)
        print("📄 工作流报告已生成: output/workflow_report.md")
        print("="*70)

    def _create_pull_request(self, refactor_result: RefactorResult):
        """自动创建 Pull Request"""
        print("\n🔀 自动创建 Pull Request...")

        # 这里是简化实现，实际会调用 GitHub/GitLab API
        pr_info = {
            "title": f"🔧 [Auto] 代码重构 - {refactor_result.plan.plan_id}",
            "body": refactor_result.pr_description,
            "branch": self.working_branch,
            "base": "main",
            "labels": ["auto-refactor", "ai-generated"]
        }

        with open("output/pr_info.json", "w", encoding="utf-8") as f:
            json.dump(pr_info, f, indent=2, ensure_ascii=False)

        print(f"   ✅ PR 信息已保存: output/pr_info.json")
        print(f"   📝 标题: {pr_info['title']}")


def main():
    """主函数 - 演示完整工作流"""
    import argparse

    parser = argparse.ArgumentParser(description="CodeRefactor Orchestrator")
    parser.add_argument("--repo", default=".", help="目标仓库路径")
    parser.add_argument("--dry-run", action="store_true", help="试运行模式")
    parser.add_argument("--auto-pr", action="store_true", help="自动创建 PR")

    args = parser.parse_args()

    # 创建输出目录
    os.makedirs("output", exist_ok=True)

    # 启动工作流
    orchestrator = OrchestratorAgent(
        repo_path=args.repo,
        working_branch="auto-refactor-demo"
    )

    result = orchestrator.run_full_workflow(
        dry_run=args.dry_run,
        auto_create_pr=args.auto_pr
    )

    print("\n" + "="*70)
    if result["success"]:
        print("🎉 工作流执行成功！所有验证通过！")
    else:
        print("⚠️  工作流完成，但需要人工审核验证结果")
    print("="*70)


if __name__ == "__main__":
    main()
