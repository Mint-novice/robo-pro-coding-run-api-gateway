# ROBO Pro Coding · Project Tools

Generate, inspect, and validate fischertechnik ROBO Pro Coding projects (`.ft`) with Python. An optional desktop bridge opens projects and runs the application's Python generator.

**Compatibility**  ROBO Pro Coding 6.5.4 · Python 3.9+ · Windows for the desktop bridge

The project version follows the official ROBO Pro Coding version, currently `6.5.4`.

[Quick start](#quick-start) · [Example projects](examples/) · [简体中文](README.md)

## Quick start

Install the `ftg` command from the repository, then generate and validate an example project for a motor on M1.

```bash
python -m pip install -e .
ftg gen motor-run --name Motor_Run --speed 512
ftg verify Motor_Run.ft --strict
```

Open `Motor_Run.ft` in ROBO Pro Coding to view the blocks.

## Features

| Feature | Description |
| --- | --- |
| Generate and edit | Create projects with the CLI or Python API. Unpack, edit, and repack existing projects. |
| Inspect and validate | Inspect metadata, look up blocks, and check project structure, Blockly XML, and Python syntax. |
| Desktop bridge | Open projects, read the workspace, and run the in-app Python generator on Windows. |

```python
from ftgateway import build_motor_run, verify

build_motor_run("Motor_Run", speed=512).save("Motor_Run.ft")
print(verify("Motor_Run.ft", strict=True))
```

## Documentation

| Document | Contents |
| --- | --- |
| [Project format](docs/format.md) | Metadata, blocks, and Python files inside a `.ft` archive |
| [Block reference](docs/blocks.md) | Block fields, inputs, and controller pins |
| [Desktop bridge](docs/bridge.md) | Bridge setup and validation in the desktop application |
| [Troubleshooting](docs/troubleshooting.md) | Project loading, block generation, and bridge issues |
| [Agent instructions](AGENTS.md) | Project generation rules and validation commands |

## License and attribution

Unofficial community project. Original code and documentation use the [MIT license](LICENSE). See [NOTICE](NOTICE.md) for attribution and license scope for the interoperability metadata.

## Related project

[ROBO Pro Coding · Simplified Chinese Interface](https://github.com/Mint-novice/robo-pro-coding-zh) — Simplified Chinese localization for the Windows desktop application.
