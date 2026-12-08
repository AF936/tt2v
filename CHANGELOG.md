# Changelog

本文件记录 tt2v 的版本变更。格式参考 [Keep a Changelog](https://keepachangelog.com/zh-CN/1.1.0/),
版本号遵循 [语义化版本](https://semver.org/lang/zh-CN/)。

## [Unreleased]

## [0.1.0] - 2025-12-08

首个可用版本。把 CSV 真值表转换成可综合的 Verilog 有限状态机与测试台。

### Added

- `tt2v generate` 命令:读取 CSV,输出 `<module>.v` 与 `<module>_tb.v`
- `tt2v inspect` 命令:只打印识别出的状态位、D 列映射与方程,不写文件
- `--module` / `--clk` / `--rst` 选项:自定义模块名与端口名
- `--reset NAME=0|1`:逐个指定输出的复位电平,可重复
- `--stdout`:把模块源码打印到标准输出
- Python API:`load_table`、`analyse`、`generate`、`generate_from_csv`、`write_sources`
- `FsmModel` 模型对象,暴露 `input_columns`、`d_columns`、`output_columns`、
  `d_equations`、`output_equations`、`n_bits`
- 自动识别状态位列(`Q0` / `Q[0]` / `q0`),无法识别时回退为 `log2(行数)` 列
- 自动识别 D 列(`D0..Dn`),无法识别时取剩余二值列
- 单比特状态的特殊处理:`Q[0]` 自动简写为 `Q`
- 常量输出处理:全 0 输出生成 `1'b0`,全 1 生成 `1'b1`
- 三个示例工程(四路交叉口 / T 型路口 / 复杂路口)及对应期望输出
- 测试:三个示例重新生成后与 `expected/` 逐字节比对
- GitHub Actions:Python 3.9–3.12 矩阵,pytest + CLI 冒烟测试

### Notes

- 生成的表达式为**未化简的 SOP**(每行一个与项),便于对照真值表审查;
  布尔化简交给综合工具完成。
- 不生成 Vivado 工程,不执行仿真;生成的 RTL 为 Verilog-2001,已在
  Vivado 2024.1(Artix-7 `xc7a35tcsg324-1`)上验证。

## 版本号约定

| 变更类型 | 版本位 | 例子 |
|---|---|---|
| 不兼容的 API 或输出格式变化 | MAJOR | 1.0.0 |
| 向后兼容的新功能 | MINOR | 0.2.0 |
| 向后兼容的修复 | PATCH | 0.1.1 |

[Unreleased]: https://github.com/AF936/tt2v/compare/v0.1.0...HEAD
[0.1.0]: https://github.com/AF936/tt2v/releases/tag/v0.1.0
