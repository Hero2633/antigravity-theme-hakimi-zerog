# 星屿工坊 · Stellar Atelier

**v2.5.0** — 丝绒午夜曜蓝（Dark）× 云雾柔蓝（Light）Antigravity 现代双模式主题插件。

## 主题模式

| 预设 | 模式 | 配置文件 | 风格说明 |
| --- | --- | --- | --- |
| **丝绒午夜曜蓝（Midnight Orbit）** | Dark | `themes/midnight-orbit.json` | 侧栏 `#151B2E`、主画布 `#101422`、磨砂卡片 `#1B2238EB`、电光靛紫 `#5B63F6` |
| **云雾柔蓝（Morning Mist）** | Light | `themes/morning-mist.json` | 侧栏 `#D9E0EE`、主画布 `#E5E9F2`、温润卡片 `#EEF1F8EB`、电光靛紫 `#4F56E5` |

两种模式共用显示名称 **`星屿工坊 · Stellar Atelier`**，并全项通过 **WCAG AA** 对比度校验。

## 核心亮点

- **三层阶梯护眼配色**：暗色告别纯黑与复古荧光青，浅色大幅降亮告别刺眼纯白；侧栏、设置栏、卡片与发丝边框层次分明。
- **零卡顿根级视口呼吸灯**：首页与对话壁纸的呼吸灯层直接置于根 `<svg>` 百分比坐标系（不受分屏裁切），仅驱动合成层 `opacity`，无 `<filter>`、无 `mix-blend-mode`，完整支持 `prefers-reduced-motion: reduce`。
- **2× Retina 超高清 Q 版小人**：4 帧 `256 × 256` 高清精灵表以 2 倍像素密度渲染于对话右下角空白带，动态居中适配 100%–200% 全 DPI 与侧栏开合（窄屏自动隐藏），零遮挡正文与输入框。

## 启用与刷新

1. 打开 Antigravity 插件页中的 **`星屿工坊 · Stellar Atelier`**，在 **Themes** 区域点击 **Apply**。
2. 后续可在 **Settings → Appearance → Preset** 随时切换深浅模式或切回 `Default`。
3. 若从旧版本覆盖更新后按钮/开关仍显示旧颜色，请先切到 **`Default`** 再切回本主题；仍未刷新时完全退出并重启一次 Antigravity 后再点 **Apply**。

## 许可与署名

本主题沿用上游 **CC BY-NC-SA 4.0** 协议，仅供非商业用途。角色与素材来源详见 [CREDITS.txt](CREDITS.txt)。
