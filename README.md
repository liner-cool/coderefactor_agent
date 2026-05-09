# 📁 CodeRefactor Agent 项目结构

---

```
mimo-orbit-application/
├── 📄 README.md                           # 项目主文档（申请用）
├── 📄 PROJECT_STRUCTURE.md                # 本文档
├── 📄 requirements.txt                    # Python 依赖
├── 📄 .env.example                        # 环境变量示例
│
├── 📂 src/                                # 源代码目录
│   ├── 📄 __init__.py                     # 包初始化
│   ├── 📄 analyzer_agent.py               # 🔍 代码扫描 Agent
│   ├── 📄 refactor_agent.py               # ⚙️  代码重构 Agent
│   ├── 📄 validator_agent.py              # ✅ 验证测试 Agent
│   └── 📄 orchestrator.py                 # 🎯 工作流调度器
│   └── 📂 utils/                          # 工具模块
│       ├── git_utils.py                   # Git 操作工具
│       └── test_utils.py                  # 测试辅助工具
│
├── 📂 docs/                               # 文档目录
│   ├── 📄 submission-guide.md             # 🚀 申请提交指南
│   ├── 📄 architecture.md                 # 架构设计文档
│   ├── 📄 usage-guide.md                  # 使用指南
│   └── 📂 case-studies/                   # 案例研究
│       └── enterprise-refactor-demo.md    # 企业重构案例
│
├── 📂 screenshots/                        # 📸 申请截图材料
│   ├── 📄 README.md                       # 截图说明
│   ├── workflow-demo.png                  # 工作流运行截图
│   ├── token-usage.png                    # Token 用量截图
│   ├── results-dashboard.png              # 结果看板截图
│
├── 📂 assets/                             # 🎨 素材目录
│   └── architecture-diagram.png           # 系统架构图
│
├── 📂 tests/                              # 🧪 测试目录
│   ├── test_analyzer.py                   # 扫描 Agent 测试
│   ├── test_refactor.py                   # 重构 Agent 测试
│   ├── test_validator.py                  # 验证 Agent 测试
│   └── test_integration.py                # 集成测试
│
└── 📂 output/                             # 📊 运行输出目录
    ├── scan_report.json                   # 扫描报告
    ├── refactor_log.txt                   # 重构日志
    ├── validation_report.md               # 验证报告
    ├── workflow_report.md                 # 工作流总报告
    └── pr_info.json                       # PR 信息
```

---

## 🎯 核心模块说明

### 1. CodeAnalyzerAgent (`src/analyzer_agent.py`)
**职责：** 全量代码库扫描与技术债识别

**核心能力：**
- 基于 MiMo 100 万上下文窗口的全代码库理解
- 多维度技术债识别（代码异味、架构问题、安全漏洞等）
- 风险评估与优先级排序
- 静态规则检查

---

### 2. CodeRefactorAgent (`src/refactor_agent.py`)
**职责：** 重构计划生成与代码修改执行

**核心能力：**
- 15+ 步长链推理，深度分析重构方案
- 架构规范对齐，确保修改符合企业标准
- 增量代码生成，最小化影响范围
- 风险评估与回滚策略设计
- 自动生成 PR 描述

---

### 3. ValidatorAgent (`src/validator_agent.py`)
**职责：** 重构后的自动验证闭环

**核心能力：**
- 基于变更点自动生成单元测试
- 运行全量回归测试套件
- 代码质量门禁检查（覆盖率、复杂度等）
- CI 流水线集成
- 验证报告生成

---

### 4. OrchestratorAgent (`src/orchestrator.py`)
**职责：** 协调三个 Agent 的完整工作流

**核心能力：**
- 工作流编排与状态管理
- 进度跟踪与指标收集
- 异常处理与重试机制
- 报告汇总与输出
- 自动 PR 创建（可选）

---


*项目版本: v1.0.0*