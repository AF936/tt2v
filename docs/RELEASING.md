# 发布流程

本文说明如何把 tt2v 发到 [TestPyPI](https://test.pypi.org) 试水,再发到正式 [PyPI](https://pypi.org)。
**上传那一步需要你自己的 token**,仓库里不放任何凭据。

> 先记住一条:PyPI 上的版本号**一经上传就永久占用**,不能覆盖、也不能删掉重传。
> 所以先走 TestPyPI,把 `pip install` 跑通再发正式版。

---

## 0. 一次性准备

```bash
pip install build twine
```

两个账号(分开注册,互不通用):

| 用途 | 地址 |
|---|---|
| 正式 | https://pypi.org/account/register/ |
| 试水 | https://test.pypi.org/account/register/ |

两个站都要开 **2FA**(Account settings → Two-factor authentication),否则无法生成 token。

## 1. 定版本号

改 `pyproject.toml`:

```toml
version = "0.1.0"
```

同时在 `CHANGELOG.md` 把 `[Unreleased]` 下的条目移到 `[0.1.0] - YYYY-MM-DD`。

## 2. 构建

```bash
rm -rf dist/ build/        # Windows: rmdir /s /q dist build
python -m build
```

产物:

```
dist/tt2v-0.1.0.tar.gz
dist/tt2v-0.1.0-py3-none-any.whl
```

检查元数据是否合法:

```bash
twine check dist/*
```

期望输出 `Passed`。

**打开发布包确认没把不该带的东西打进去**:

```bash
python -c "import zipfile;print('\n'.join(zipfile.ZipFile('dist/tt2v-0.1.0-py3-none-any.whl').namelist()))"
```

## 3. 先发 TestPyPI

### 3.1 生成 token

TestPyPI → Account settings → API tokens → **Add API token**

- 首次只能选 “Entire account”;发过一次后可以收窄到 “Project: tt2v”
- 复制形如 `pypi-AgEIcHlwaS5vcmc...` 的字符串(只显示一次)

### 3.2 上传

```bash
twine upload --repository testpypi dist/*
```

用户名填 `__token__`,密码粘贴 token。

### 3.3 安装验证

TestPyPI 与正式库是隔离的,只有你自己的包在上面,依赖(pandas)不在,所以要加 `--extra-index-url`:

```bash
pip install --index-url https://test.pypi.org/simple/ \
            --extra-index-url https://pypi.org/simple/ \
            tt2v==0.1.0
```

装好后验证:

```bash
tt2v --version
tt2v generate examples/machine1/state_machine.csv -o /tmp/out --reset R_NS=1 --reset R_EW=1
```

确认无误后**先卸载**,避免影响后续测试:

```bash
pip uninstall -y tt2v
```

## 4. 发正式 PyPI

```bash
twine upload dist/*
```

同样用 `__token__` + 正式站的 token。成功后会出现在 `https://pypi.org/project/tt2v/`。

稍等一两分钟,然后:

```bash
pip install tt2v
```

## 5. token 放哪

三种方式,任选其一。**都不要提交到仓库**。

| 方式 | 命令 |
|---|---|
| 交互输入(最安全) | 直接 `twine upload`,提示时粘贴 |
| 环境变量(适合 CI) | `TWINE_USERNAME=__token__`、`TWINE_PASSWORD=pypi-xxx` |
| `~/.pypirc`(本机方便) | 见下 |

```ini
# ~/.pypirc   (Windows: C:\Users\<你>\.pypirc)
[distutils]
index-servers =
    pypi
    testpypi

[pypi]
username = __token__
password = pypi-xxxxxxxx

[testpypi]
repository = https://test.pypi.org/legacy/
username = __token__
password = pypi-yyyyyyyy
```

`.pypirc` 权限设为仅本人可读。**永远不要**把它或 token 写进 git。

## 6. 常见报错

| 报错 | 原因 | 处理 |
|---|---|---|
| `400 File already exists` | 该版本号已上传过 | 不能重传。升版本号(0.1.0 → 0.1.1)重新构建 |
| `403 Invalid or non-existent authentication` | token 错、过期,或用户名不是 `__token__` | 重新生成 token;确认用户名写 `__token__` |
| `403 The user 'xxx' isn't allowed to upload to project` | token 权限范围不含该项目 | token 选 “Project: tt2v”,或首次用 Entire account |
| `400 Invalid value for classifiers` | `pyproject.toml` 里的 classifier 不在 PyPI 允许列表 | 删掉可疑的那条,或对照 https://pypi.org/classifiers/ |
| `README` 渲染报错,上传失败 | `readme` 内容类型判定错误 | 在 `pyproject.toml` 写 `readme = "README.md"`(已配置) |
| 装上了但 `import tt2v` 失败 | 包目录没被打进 wheel | 检查 `[tool.hatch.build.targets.wheel] packages = ["src/tt2v"]` |
| `ImportError: pandas` | 依赖没装上 | 确认 `dependencies = ["pandas>=2.0"]`,且安装时没加 `--no-deps` |
| 上传到了 TestPyPI 却从正式库装不到 | 两个库互相隔离 | 正式版要单独 `twine upload dist/*`(不带 `--repository`) |

## 7. 可选:用 GitHub Actions 自动发布

不想每次本地传,可以在 PyPI 配 **Trusted Publishing**,让 CI 打 tag 时自动发版,不需要长期 token。

1. PyPI → 你的项目 → Publishing → Add a new pending publisher
   - Owner: `AF936`
   - Repository: `tt2v`
   - Workflow: `release.yml`
   - Environment: `pypi`
2. 仓库加 `.github/workflows/release.yml`:

```yaml
name: release
on:
  push:
    tags: ["v*"]

jobs:
  publish:
    runs-on: ubuntu-latest
    environment: pypi
    permissions:
      id-token: write        # 关键:OIDC 需要
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: "3.12"
      - run: python -m pip install build
      - run: python -m build
      - uses: pypa/gh-action-pypi-publish@release/v1
```

3. 发版时:

```bash
git tag v0.1.0
git push origin v0.1.0
```

## 8. 首次发布检查清单

- [ ] `pyproject.toml` 里的 version / authors / description 已确认
- [ ] `CHANGELOG.md` 已更新
- [ ] `pytest` 全绿
- [ ] `python -m build` 与 `twine check dist/*` 通过
- [ ] TestPyPI 上 `pip install` 装得上、命令能跑
- [ ] `LICENSE` 存在且与 `pyproject.toml` 的 license 一致
- [ ] 仓库里没有任何 token、`.pypirc`、个人联系信息(除署名)
- [ ] 打 tag `vX.Y.Z` 并推送
