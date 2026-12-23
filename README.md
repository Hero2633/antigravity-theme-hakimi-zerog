# 星屿工坊 · Stellar Atelier

Gemini 娘的私人天文工作室 Antigravity 主题插件（**v1.6.2**），内置深浅双模式配色、动态星空流星雨壁纸，以及贴合对话输入框上沿的 **`128 × 128`** 高清无损 Q 版像素 Gemini 娘互动剧场。

## 主题模式

| 预设 | 模式 | 主题文件 | 风格说明 |
| --- | --- | --- | --- |
| **夜轨（Midnight Orbit）** | Dark | `stellar-atelier/themes/midnight-orbit.json` | 靛蓝夜空与带环行星，暖金边框与星轨紫/极光青语法色 |
| **晨雾（Morning Mist）** | Light | `stellar-atelier/themes/morning-mist.json` | 雾灰蓝柔雾背景与黄铜望远镜，语义色与语法色针对聊天阅读区对比度优化 |

两种模式共用显示名称 **`星屿工坊 · Stellar Atelier`**，可在深浅色切换时保持统一视觉识别。

## 预览

> 以下为 `previews/` 中的主题效果截图（双击根目录 [Preview.html](Preview.html) 可在浏览器离线切换晨雾/夜轨、首页/对话、动效与强对比度）。

| 夜轨 · 首页 | 夜轨 · 对话 |
| --- | --- |
| ![夜轨首页](previews/dark-home.png) | ![夜轨对话](previews/dark-chat.png) |

| 晨雾 · 首页 | 晨雾 · 对话 |
| --- | --- |
| ![晨雾首页](previews/light-home.png) | ![晨雾对话](previews/light-chat.png) |

## 壁纸与互动剧场（v1.6.2）

- **首页（Home）**：`2560 × 1440` 合成底图叠加闪烁星尘与窗外三波次流星雨（12 秒周期），支持宽屏/窄屏响应及超宽屏对齐，并固定流星裁剪区防止越出窗框。
- **对话背景（Chat）**：底图与星尘/流星雨共用同一 `viewBox` 与 `slice` 策略，任意窗口宽高比下保持对齐；浅色模式中心阅读区使用柔雾遮罩增强可读性。
- **对话栏前景（Chat Column）**：
  - 固定底边锚点 `y="100%"`，将脚底锁定在距容器底部 `98px` 的单行输入框正上沿。
  - **`128 × 128`** 高清无损 WebP 展示框（有效人高 ~`114px`，1:1 匹配精灵表源图），包含 4 帧慢步循环、正面微笑待机、猫爪 Wink、坐地抱笔记本敲代码与凌空大跳。
  - 96 秒慢节奏拟人剧本，穿插音符哼歌、猫爪闪光、思考气泡与灵光四角星、暖茶小歇、犯困 `Zzz`、惊醒 `!`、可变形四角星小跟宠、星尘喷泉与稀有带环小行星彩蛋（192 秒周期）。
  - 支持系统 `prefers-reduced-motion: reduce` 偏好：停用装饰动效与彩蛋，保留静止待机立绘与四角星小跟宠。
- **强对比度（Strong Contrast）**：强化 `sidebarStrong`、`cardStrong`、`borderStrong` 与 `cardBorderStrong` 轮廓层级。

## 目录结构

```text
.
├── stellar-atelier/    # Antigravity 本地主题插件本体（可直接安装）
│   ├── plugin.json     # 插件清单（v1.6.2）
│   ├── themes/         # midnight-orbit.json / morning-mist.json
│   ├── assets/         # 首页、对话背景、对话栏前景 SVG 与插件图标
│   ├── README.md       # 插件说明
│   └── CREDITS.txt     # 素材与角色署名
├── outputs/            # 两张 2560 × 1440 无界面插画与 CREDITS.txt
├── previews/           # 首页/对话截图、Orbit.gif 与 Stellar-Atelier.mp4
├── work/               # 壁纸与精灵表构建源码及核心输入素材
├── Preview.html        # 单文件离线交互预览页
├── README.txt          # 简洁使用说明
└── 主题切换.pyw         # Antigravity 浅色/深色主题辅助切换小工具
```

## 安装与启用

1. 将完整的 `stellar-atelier/` 文件夹复制到全局插件目录：`~/.gemini/config/plugins/stellar-atelier`（Windows 为 `%USERPROFILE%\.gemini\config\plugins\stellar-atelier`）。
2. 在 Antigravity 插件页启用 **`星屿工坊 · Stellar Atelier`**，在 **Themes** 区域点击 **Apply** 应用当前模式主题，打开 **New chat** 或任意对话预览壁纸效果。
3. 后续可在 **Settings → Appearance → Preset** 中随时切换深浅模式或恢复为 `Default`。

## 本地重建壁纸与精灵资源

安装 Python 依赖 `pillow`、`numpy`、`scipy` 后，在仓库根目录执行：

```bash
# 重新处理 4x2 绿幕 Q 版像素精灵表（生成 work/chibi-strip.png 与质检图 work/check-chibi-strip.png）
python work/process_sprites.py

# 重新构建 stellar-atelier/assets/ 下的全部 SVG 壁纸
python work/build_themes.py
```

## 许可与署名

本主题沿用上游 **CC BY-NC-SA 4.0** 协议，仅供非商业用途，分享时请保留署名、注明修改并以相同方式共享。完整出处与修改说明见 [stellar-atelier/CREDITS.txt](stellar-atelier/CREDITS.txt) 与 [outputs/CREDITS.txt](outputs/CREDITS.txt)。
