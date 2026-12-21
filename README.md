# ROBO Pro Coding · 工程工具

用 Python 生成、检查和校验慧鱼 ROBO Pro Coding 的 `.ft` 工程，也可通过桌面桥接打开工程并生成 Python 代码。

**适用版本**　ROBO Pro Coding 6.5.4 · Python 3.9+ · 桌面桥接支持 Windows

项目版本跟随 ROBO Pro Coding 的官方软件版本，当前为 `6.5.4`。

[快速开始](#快速开始) · [示例工程](examples/) · [English](README.en.md)

## 快速开始

在仓库目录安装命令行工具 `ftg`，生成并校验一个 M1 电机示例。

```bash
python -m pip install -e .
ftg gen motor-run --name Motor_Run --speed 512
ftg verify Motor_Run.ft --strict
```

校验通过后，可在 ROBO Pro Coding 中打开 `Motor_Run.ft` 查看积木。

## 功能范围

| 功能 | 说明 |
| --- | --- |
| 生成与编辑 | 从命令行或 Python API 创建工程，也可解包、修改并重新打包 |
| 检查与校验 | 查看工程元数据、查询积木目录，检查工程结构、Blockly XML 和 Python 语法 |
| 桌面桥接 | 在 Windows 客户端打开工程，读取工作区并调用应用内的 Python 生成器 |

## 文档

| 文档 | 内容 |
| --- | --- |
| [使用详解](README.zh-CN.md) | 命令行、Python API 与验证记录 |
| [工程格式](docs/format.md) | `.ft` 中的元数据、积木与 Python 文件 |
| [积木参考](docs/blocks.md) | 积木字段、输入和控制器端口 |
| [桌面桥接](docs/bridge.md) | 桥接设置与应用内验证 |
| [排错指南](docs/troubleshooting.md) | 工程打开、积木生成与桥接的常见问题 |
| [智能体使用说明](AGENTS.md) | 工程生成规则与校验流程 |

## 许可与声明

非官方社区项目。自编代码与文档采用 MIT 许可。积木目录等互操作性资料的权利说明见 [NOTICE](NOTICE.md)。[MIT 许可证](LICENSE)

## 相关项目

[ROBO Pro Coding · 简体中文界面](https://github.com/Mint-novice/robo-pro-coding-zh) — 为 Windows 桌面客户端提供简体中文界面。
