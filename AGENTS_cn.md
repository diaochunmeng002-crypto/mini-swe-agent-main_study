# mini-SWE-agent 概述

- mini-SWE-agent 实现了一个 AI 软件工程 agent，用于解决 GitHub issues 和类似的编程挑战
- 这个项目的理念是编写最简单、最小、最易读的 agent。

项目结构如下

```bash
minisweagent/__init__  # Protocols/interfaces for all base classes
minisweagent/agents  # Agent control flow & loop
minisweagent/environments  # Executing agent actions
minisweagent/models  # LM interfaces
minisweagent/run  # Run scripts that serve as an entry point
```

- 项目拥抱多态：每个单独的类都应保持简单，同时我们提供多种替代方案
- 每个用例都应从一个运行脚本开始，由该脚本选择一个 agent、environment 和 model 类来运行

# 风格指南

1. 目标 Python 版本为 3.10 或更高
2. 使用带类型注解的 Python。使用 `list`，而不是 `List`。
3. 使用 `pathlib`，而不是 `os.path`。优先使用 `Path.read_text()`，而不是 `with ...open()` 结构。
4. 使用 `typer` 添加接口
5. 尽量减少代码注释，只突出特别难以理解的逻辑问题
6. 除非明确要求，否则不要在 README 中追加内容
7. 使用 `jinja` 格式化模板
8. 使用 `dataclass` 保存配置
9. 除非明确要求，否则不要捕获异常。
10. 编写简洁、简短、最小的代码。
11. 在大多数情况下，避免仅仅为了传给函数而初始化变量。相反，直接将表达式传给函数。
12. 并非每个异常都必须被捕获。异常是向用户展示问题的好方法。
13. 本仓库鼓励最简代码。尽量做到尽可能简洁。

以下是规则 11 的示例：

```python
# bad
a = func()
Class(a)

# good
Class(func())
```

## 测试风格

1. 使用 `pytest`，而不是 `unittest`。
2. <IMPORTANT>不要 mock/patch 任何未明确要求你 mock/patch 的内容</IMPORTANT>
3. 避免编写琐碎的测试。每个测试都应至少检验一个失效点，最好检验多个失效点
4. 避免像下面这样把代码拆成多行：`a=func()\n assert a=b`。相反，只需写成 `assert func() == b`
5. `pytest.mark.parametrize` 的第一个参数应该是元组（不是字符串！不是列表！），第二个参数必须是列表（不是元组！）。

以下是规则 4 的示例：

```python
# bad
result = func()
assert result == b

# good
assert func() == b
```

# 提交信息

提交信息使用以下格式：

- `ci: description` 用于所有与测试相关的更改，以及对 GitHub workflows 等的更改
- `dev: description` 用于开发相关的更改，包括对 cursor 或 claude 规则的更新
- `fix(component): description` 用于错误修复
- `feat(component): description` 用于新功能
- `enh(component): description` 用于功能增强
- `docs: description` 用于文档
- `ref(component): description` 用于重构
- `chore: description` 用于维护任务（pre-commit hooks、imports 等）

通常，描述应侧重于更改的意图，而不是实现细节。

## 风格说明

<IMPORTANT>请**不要**在提交信息或 trailer 中添加 "Co-authored-by: Cursor" 行。</IMPORTANT>

## 审查

准备提交信息时，应标出提交前需要解决的关键问题。不要标出风格问题或微小改动。

应标出以下问题：

- 任何可能意外引发未处理异常的情况
- 任何看起来逻辑错误或不一致的内容
- 对协议/接口的破坏性更改，却没有对实现进行相应更新

将以下风格问题标为次要问题：

- 导入语句不在文件顶部

## 组件

在 `fix`、`feat`、`enh` 和 `ref` 提交中，使用以下组件名（放在括号内）：

- `models` - 对 model 接口的更改（litellm, anthropic, openai, portkey, openrouter）
- `agents` - 对 agent 类的更改（default, interactive, multimodal）
- `env` - 对环境接口的更改（docker, local, singularity, bubblewrap, swerex）
- `config` - 对配置文件或配置处理的更改
- `run` - 对运行脚本（mini, hello_world）的更改
- `benchmarks` - 对基准测试运行器（swebench, inspector）的更改
- `cli` - 对 CLI 参数处理的更改
- `deps` - 依赖项更新
