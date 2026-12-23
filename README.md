# 星屿工坊 · Stellar Atelier

**v2.5.0** — Antigravity 现代极简双模式主题插件：**丝绒午夜曜蓝（Dark）** × **云雾柔蓝（Light）**。

告别旧版天文台杂乱元素与刺眼荧光/纯白配色，采用三层清晰阶梯的护眼现代色板、纯 GPU 合成层根级视口呼吸灯，以及稳居对话右下角空白区的 **`2× Retina` 超高清 Q 版 Gemini 娘**互动陪伴。

---

## 核心特性

- **双模式护眼现代配色（全项通过 WCAG AA 对比度校验）**
  - **丝绒午夜曜蓝 · Dark**（`midnight-orbit`）：侧栏 `#151B2E` → 主画布 `#101422` → 浮起磨砂卡片 `#1B2238EB`，搭配冷紫蓝发丝边与电光靛紫主色 `#5B63F6`（正文对比度 `16.40:1`，侧栏 `15.29:1`，主按钮 `4.60:1`）。
  - **云雾柔蓝 · Light**（`morning-mist`）：侧栏 `#D9E0EE` → 主画布 `#E5E9F2` → 温润卡片 `#EEF1F8EB`，大幅降低眩光刺眼感，统一电光靛紫主色 `#4F56E5`（正文对比度 `13.34:1`，侧栏 `12.24:1`，主按钮 `5.53:1`）。
- **零卡顿根级视口呼吸灯**：首页与对话背景呼吸光层直接挂载于根 `<svg>` 百分比坐标系（不受分屏裁切影响），仅驱动纯合成层 `opacity`（`4.4s–7.2s` 柔和起伏），**零 `<filter>`、零 `mix-blend-mode`、零 `<script>`**；完整支持系统 `prefers-reduced-motion: reduce`。
- **2× Retina 超高清 Q 版小人陪伴**：从 `1344 × 756` 原图提取 4 帧 `256 × 256` 高清透明精灵表（以 `512 × 128` 2 倍像素密度渲染于 `128 × 128` 框内），使用真实 CSS 宽度公式动态居中于输入框右侧空白带（适配 100%–200% 全 DPI 及侧栏开合，窄屏自动隐藏），**零遮挡正文、按钮与输入框**。
- **源码与构建产物分离 + GitHub Actions 自动打包**：仓库仅追踪源码、配置与 2 张输入原图，所有编译壁纸、`Preview.html` 与分发 zip 均由 `work/build.py` 或 CI 流水线自动生成。

---

## 效果预览

> 以下截图由无头浏览器基于 `work/preview_template.html` 中的纯虚构演示数据生成，不含任何真实对话、账号或个人路径。

| 丝绒午夜曜蓝 · 首页（Dark） | 丝绒午夜曜蓝 · 对话（Dark） |
| --- | --- |
| ![丝绒午夜曜蓝首页](previews/dark-home.png) | ![丝绒午夜曜蓝对话](previews/dark-chat.png) |

| 云雾柔蓝 · 首页（Light） | 云雾柔蓝 · 对话（Light） |
| --- | --- |
| ![云雾柔蓝首页](previews/light-home.png) | ![云雾柔蓝对话](previews/light-chat.png) |

---

## 方式一：下载 Release 成品包安装（推荐，免装 Python）

1. 前往本仓库 **GitHub Releases** 页面，下载最新版本的 **`stellar-atelier-v*.zip`**（可选同时下载 `Preview.html` 在浏览器离线预览）。
2. 解压压缩包，将完整的 `stellar-atelier/` 文件夹放到 Antigravity 全局插件目录：
   - **Windows**：`%USERPROFILE%\.gemini\config\plugins\stellar-atelier`
   - **macOS / Linux**：`~/.gemini/config/plugins/stellar-atelier`
3. 打开 Antigravity 插件页，启用 **`星屿工坊 · Stellar Atelier`**，在 **Themes** 区域点击 **Apply** 即可生效。
4. 后续可在 **Settings → Appearance → Preset** 随时切换深浅模式或切回 `Default`。

> **提示（更新后配色未刷新怎么办）**：如果从旧版本覆盖更新后，壁纸变了但按钮/开关仍是旧颜色，说明客户端缓存了核心配色 `seeds`。请先在 **Settings → Appearance → Preset** 切到 **`Default`**，再切回 **`星屿工坊 · Stellar Atelier`**；如仍未刷新，**完全退出并重启一次 Antigravity** 后再点 **Apply**。

---

## 方式二：让 Antigravity Agent 帮你一键安装

直接复制下面任意一段话发给你的 Antigravity Agent 即可（无需手动操作目录）：

### 模板 A：从 GitHub Release 下载成品包安装（推荐，零依赖）

```text
请帮我安装 GitHub 仓库 https://github.com/Hero2633/antigravity-theme-hakimi-zerog 最新 Release 中的 Antigravity 主题插件：
1. 下载最新 Release 的 stellar-atelier-v*.zip 压缩包并解压，将里面的完整 stellar-atelier/ 目录安装到全局插件目录 ~/.gemini/config/plugins/stellar-atelier（Windows 为 %USERPROFILE%\.gemini\config\plugins\stellar-atelier）；如果目标目录已存在请先备份或清空再覆盖。
2. 严禁修改 ~/.gemini/config/config.json 或调用受限状态写入接口替我切换主题。
3. 验证插件目录结构完整（含 plugin.json、themes/midnight-orbit.json、themes/morning-mist.json 及 assets/ 下 5 个 SVG），并查询 GetAllPlugins（投影字段）确认已被识别。
4. 最后给我 [星屿工坊 · Stellar Atelier](customization://stellar-atelier) 链接，并提示我点击 Apply 启用（如旧配色缓存未刷新，提示我先切 Default 或重启一次后再 Apply）。
```

### 模板 B：从源码仓库克隆并本地编译安装

```text
请帮我从源码编译并安装 Antigravity 主题插件 https://github.com/Hero2633/antigravity-theme-hakimi-zerog：
1. 克隆该仓库到本地目录，并确认 Python 3.10+ 环境可用。
2. 安装依赖：pip install -r requirements.txt
3. 运行一键构建、校验与安装命令：python work/build.py --verify --install
4. 严禁修改 ~/.gemini/config/config.json，也不要将任何凭证写入 .git/config。
5. 通过 GetAllPlugins（投影字段）核实 stellar-atelier 已识别且版本号与 themes 列表正确。
6. 给我 [星屿工坊 · Stellar Atelier](customization://stellar-atelier) 链接，提示我点击 Apply 启用（覆盖更新时提醒我切一次 Default 或重启刷新缓存）。
```

> **Agent 安装规范**：本主题插件遵循 Antigravity 官方插件协议，安装目录名必须为 `stellar-atelier`，并仅使用 `customization://stellar-atelier` 引导用户手动启用/应用，绝不直接篡改 `config.json`。

---

## 方式三：从源码编译、校验与打包

### 环境要求

- Python **3.10+**
- 依赖：`pillow>=10.0.0`、`numpy>=1.26.0`、`scipy>=1.11.0`

### 常用命令

```bash
# 1. 安装构建依赖
pip install -r requirements.txt

# 2. 仅从源码编译全部壁纸与离线预览页 Preview.html
python work/build.py

# 3. 编译并运行完整校验（XML 安全性 / 体积 <= 512 KiB / 双模式 24 项 WCAG AA 对比度）
python work/build.py --verify

# 4. 编译、校验并打包分发产物至 dist/（stellar-atelier-v<version>.zip + Preview.html）
python work/build.py --verify --package

# 5. 编译、校验并直接安装到本机 ~/.gemini/config/plugins/stellar-atelier
python work/build.py --verify --install
```

构建完成后，直接用浏览器双击根目录生成的 `Preview.html` 即可离线切换**深浅模式 / 首页与对话 / 动效开关 / 强对比度**；也支持 URL 参数预览（如 `?mode=light&surface=home&clean=1`）。

---

## GitHub Actions 自动化打包与发版

仓库内置 `.github/workflows/release.yml` 流水线：

- **每次 Push / PR 到 `main`**：自动在 `ubuntu-latest` 上安装 Python 依赖、运行 `python work/build.py --verify --package` 完成全量编译与 WCAG/SVG 校验，并将 `dist/` 上传为 Actions Artifact（保留 30 天）。
- **推送 `v*` 标签自动发布 Release**：

```bash
# 1. 先更新 stellar-atelier/plugin.json 中的 version 字段并提交
git tag -a v2.5.1 -m "Release v2.5.1"
git push origin v2.5.1
```

流水线会自动创建（或覆盖更新）对应的 GitHub Release，并附上 `stellar-atelier-v*.zip` 与 `Preview.html`。

---

## 仓库目录结构

```text
.
├── .github/workflows/release.yml   # GitHub Actions 自动构建、校验与 Release 流水线
├── requirements.txt                # 构建依赖（pillow / numpy / scipy）
├── previews/                       # 零隐私渲染预览截图（dark/light × home/chat）
├── stellar-atelier/                # 插件源码目录（仅追踪清单、配色、文档与图标）
│   ├── plugin.json                 # 插件清单（v2.5.0）
│   ├── themes/
│   │   ├── midnight-orbit.json     # 丝绒午夜曜蓝（Dark）配色令牌
│   │   └── morning-mist.json       # 云雾柔蓝（Light）配色令牌
│   ├── assets/observatory.svg      # 插件图标（其余 4 个壁纸 SVG 为编译产物，不入库）
│   ├── README.md                   # 插件详情页说明
│   └── CREDITS.txt                 # 角色与素材署名
├── work/                           # 构建源码、预览模板与 2 张核心输入原图
│   ├── build.py                    # 统一构建 / 校验 / 打包 / 安装入口
│   ├── build_dark_prism.py         # 暗色丝绒午夜曜蓝壁纸构建器
│   ├── build_themes.py             # 通用基础图像与渐变工具
│   ├── corner_pet.py               # 右下角 2× Retina 高清居中 Q 版小人生成器
│   ├── make_hd_act_strip.py        # 4 帧高清透明精灵表处理脚本
│   ├── make_light_home.py          # 浅色云雾柔蓝首页底图合成器
│   ├── process_sprites.py          # 绿幕洪泛抠图与去绿边基础模块
│   ├── upgrade_light_breathing.py  # 浅色护眼首页/对话壁纸构建器
│   ├── preview_template.html       # 离线交互预览页模板（纯虚构演示数据）
│   ├── aura-dark-home-raw.png      # 核心输入原图：暗色右侧角色
│   └── chibi-sheet-raw.png         # 核心输入原图：4×2 Q 版精灵表
└── outputs/CREDITS.txt             # 素材署名备份
```

> **不提交到 Git 的编译产物**（已在 `.gitignore` 中忽略，由 `work/build.py` 或 CI 生成）：`dist/`、`*.zip`、`Preview.html`、`outputs/*.jpg`、`stellar-atelier/assets/*-{home,chat}.svg` 以及 `work/` 下的所有中间 PNG 与 `__pycache__/`。

---

## 许可与署名

本主题沿用上游 **CC BY-NC-SA 4.0** 协议，仅供非商业用途，分享时请保留署名、注明修改并以相同方式共享。完整出处与修改说明见 [stellar-atelier/CREDITS.txt](stellar-atelier/CREDITS.txt) 与 [outputs/CREDITS.txt](outputs/CREDITS.txt)。
