# 发布流程

分发有两条路:

| 方式 | 需要什么 | 现状 |
|---|---|---|
| **A. GitHub Releases** | 一个 GitHub 仓库 | ✅ 当前采用 |
| B. PyPI | 账号 + 2FA + API token | 未采用,见文末 |

---

# 方式 A:GitHub Releases

不需要账号审核,不需要 2FA。

## A1. 定版本号

改 `pyproject.toml` 的 `version`,并把 `CHANGELOG.md` 里 `[Unreleased]` 的内容移到新版本标题下。

## A2. 构建

```bash
rm -rf dist/
python -m build
```

得到:

```
dist/tt2v-0.1.0-py3-none-any.whl
dist/tt2v-0.1.0.tar.gz
```

## A3. 生成校验和

```bash
cd dist && sha256sum * > SHA256SUMS && cd ..
```

Windows:

```powershell
Get-ChildItem dist\* | ForEach-Object { (Get-FileHash $_.FullName -Algorithm SHA256).Hash + "  " + $_.Name } | Set-Content dist\SHA256SUMS
```

## A4. 打 tag 并推送

```bash
git tag v0.1.0
git push origin main --tags
```

## A5. 在 GitHub 上创建 Release

网页操作:

1. 仓库页右侧 **Releases** → **Draft a new release**
2. **Choose a tag**:`v0.1.0`(选刚推上去的)
3. **Release title**:`v0.1.0`
4. 描述里写本版变更(可直接粘 CHANGELOG 的条目)
5. **Attach binaries**:把 `dist/` 下三个文件拖进去
   - `tt2v-0.1.0-py3-none-any.whl`
   - `tt2v-0.1.0.tar.gz`
   - `SHA256SUMS`
6. **Publish release**

## A5b. CI 会顺手构建一次

推送 `v*` tag 时,`.github/workflows/release.yml` 会自动打包并把 `dist/` 上传为 workflow artifact
(Actions 页面 → 对应 run → Artifacts → dist),可以直接下载,和本地 `python -m build` 结果一致。

## A6. 验证

```bash
pip install https://github.com/AF936/tt2v/releases/download/v0.1.0/tt2v-0.1.0-py3-none-any.whl
tt2v --version
```

用户也可以直接从仓库装:

```bash
pip install git+https://github.com/AF936/tt2v.git
```

## A7. 注意事项

- **每次发新版都要改版本号**。pip 会缓存已下载的 wheel,同名同版本即使内容变了也不会重装。
- tag 名和 `pyproject.toml` 的版本号保持一致(`v0.1.0` ↔ `0.1.0`)。
- 如果改了产物,重新 `python -m build` 并重新上传 asset,不要只改 Release 描述。

---

# 方式 B:PyPI(需要 2FA,当前未采用)

以下是将来 2FA 可用时的流程,现阶段可以先不看。

**上传那一步需要你自己的 token**,仓库里不放任何凭据。

> PyPI 上的版本号**一经上传就永久占用**,不能覆盖、也不能删掉重传。
> 所以先走 TestPyPI,把 `pip install` 跑通再发正式版。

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

## 1. 定版本号(PyPI)

改 `pyproject.toml`:

```toml
version = "0.1.0"
```

同时在 `CHANGELOG.md` 把 `[Unreleased]` 下的条目移到 `[0.1.0] - YYYY-MM-DD`。

## 2. 构建(PyPI)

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
   - Workflow: `publish-pypi.yml`
   - Environment: `pypi`
2. 仓库加 `.github/workflows/publish-pypi.yml`(不要覆盖已有的 `release.yml`):

```yaml
name: publish-pypi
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
