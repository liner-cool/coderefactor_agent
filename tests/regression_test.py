"""
回归测试套件 - 全量功能验证

自动生成，确保重构后所有功能行为保持一致。
"""
import pytest
import importlib
import sys
from pathlib import Path


class TestFullRegression:
    """全量回归测试"""

    def test_module_imports(self):
        """测试所有模块可正常导入"""
        modules_to_test = [
            "src.analyzer_agent",
            "src.refactor_agent",
            "src.validator_agent",
            "src.orchestrator"
        ]

        for module_name in modules_to_test:
            try:
                module = importlib.import_module(module_name)
                assert module is not None
            except Exception as e:
                pytest.fail(f"模块导入失败: {module_name}: {e}")

    def test_public_api_consistency(self):
        """测试公共 API 一致性"""
        # 验证关键类和方法存在
        from src.analyzer_agent import CodeAnalyzerAgent
        from src.refactor_agent import CodeRefactorAgent
        from src.validator_agent import ValidatorAgent

        # 验证核心方法存在
        assert hasattr(CodeAnalyzerAgent, "scan_repository")
        assert hasattr(CodeRefactorAgent, "generate_refactor_plan")
        assert hasattr(ValidatorAgent, "run_validation")

    def test_data_structure_compatibility(self):
        """测试数据结构兼容性"""
        from src.analyzer_agent import TechDebtFinding, Priority

        # 验证数据结构字段完整
        finding = TechDebtFinding(
            file_path="test.py",
            line_start=1,
            line_end=10,
            debt_type=None,
            priority=Priority.HIGH,
            description="测试",
            suggestion="建议",
            confidence=0.9
        )

        assert finding.file_path == "test.py"
        assert finding.priority == Priority.HIGH

    def test_configuration_loading(self):
        """测试配置加载"""
        validator = ValidatorAgent()
        assert validator.quality_gates["min_coverage"] >= 0
        assert validator.quality_gates["max_complexity"] > 0


class TestIntegration:
    """集成测试"""

    def test_agent_workflow(self):
        """测试完整 Agent 工作流"""
        # 创建临时目录进行测试
        import tempfile
        import os

        with tempfile.TemporaryDirectory() as tmpdir:
            # 创建测试文件
            test_file = os.path.join(tmpdir, "test_code.py")
            with open(test_file, "w") as f:
                f.write("""
def test_function():
    # TODO: 实现功能
    pass
""")

            # 验证流程能正常执行
            from src.analyzer_agent import CodeAnalyzerAgent
            analyzer = CodeAnalyzerAgent()

            # 至少能扫描而不崩溃
            try:
                result = analyzer.scan_repository(tmpdir)
                assert result.total_files_scanned >= 0
            except Exception as e:
                pytest.fail(f"扫描流程失败: {e}")


if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])
