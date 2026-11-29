\# Infinity Nikki 跨服工具 (Nikki换服)



<div align="center">

&#x20; <img src="https://img.shields.io/badge/Python-3.10+-blue.svg" alt="Python Version">

&#x20; <img src="https://img.shields.io/badge/Platform-Windows-lightgrey.svg" alt="Platform">

&#x20; <img src="https://img.shields.io/badge/License-MIT-green.svg" alt="License">

</div>



<p align="center">一个专为《无限暖暖》(Infinity Nikki) 打造的轻量级、单文件跨服启动工具。</p>



\## 📖 简介



你是否厌倦了为了玩不同区服（国服 / 外服）而下载两份几十 G 的游戏客户端？

本工具旨在解决这一痛点。\*\*你只需要下载任意一个区服的客户端，配合本工具，即可无缝在国服（CN）与外服（Global/TW）之间来回切换并启动游戏。\*\*



告别原版混乱、容易报错的批处理脚本，提供现代化 UI、自动管理员权限申请、以及严密的防呆逻辑。



\## ✨ 核心特性



\- \*\*📦 单文件绿色版\*\*：已将双服核心入口文件压缩打包进 `exe`，体积仅约 10MB，无需额外配置文件。

\- \*\*🧠 智能环境识别\*\*：直接通过 Windows API 读取 `launcher.exe` 的「文件说明」属性，精准判断当前启动器是国服还是外服。

\- \*\*🛡️ 强力防呆机制\*\*：

&#x20; - 强制检测 `launcher.exe` 是否在同一目录，防止乱解压污染文件。

&#x20; - 自动修正 `product.db` 中的 `name` 字段，完美骗过启动器的“获取游戏”检测。

&#x20; - 智能拦截“启动器混用”（如国服启动器强行启动外服），并提供醒目警告。

\- \*\*🎨 现代化 UI\*\*：基于 Tkinter 编写的深色主题界面，多线程处理文件替换，拒绝启动卡顿。

\- \*\*⚙️ 全自动流程\*\*：自动结束残留进程、自动替换 `InfinityNikki.exe`、自动修改配置文件、自动拉起游戏。



\## 🚀 如何使用



1\. 前往右侧的 \[Releases](../../releases) 页面，下载最新版本的 `Nikki暖暖换服.exe`。

2\. 找到你的游戏安装根目录（即包含 `launcher.exe` 的目录）。

&#x20;  - 国服通常在：`I:\\InfinityNikki Launcher`

&#x20;  - 外服通常在：`I:\\InfinityNikkiGlobal Launcher`

3\. 将 `Nikki暖暖换服.exe` 复制到该目录下（必须与 `launcher.exe` 同级）。

4\. 双击运行 `Nikki暖暖换服.exe`。

&#x20;  - 程序会自动识别当前环境。

&#x20;  - 点击 \*\*「切换并启动 国服 (CN)」\*\* 或 \*\*「切换并启动 外服 (TW)」\*\*。

5\. 喝口水，游戏会自动启动！



\## 🔧 技术原理解析



《无限暖暖》的双服切换之所以令人头疼，是因为启动器对目录结构和配置要求极为严格：

\- 国服启动器只认 `InfinityNikki` 文件夹和 `"InfinityNikki Launcher"` 的配置。

\- 外服启动器只认 `InfinityNikkiGlobal` 文件夹和 `"InfinityNikkiGlobal Launcher"` 的配置。

\- 决定你进入哪个服务器的，其实只是子目录下那个 1MB 大小的 `InfinityNikki.exe`。



\*\*本工具的执行逻辑如下：\*\*

1\. \*\*环境嗅探\*\*：通过 `ctypes.windll.version` 提取当前目录下 `launcher.exe` 的 `FileDescription` 属性。

2\. \*\*精准定位\*\*：根据当前启动器的身份，锁定对应的游戏文件夹（`InfinityNikki` 或 `InfinityNikkiGlobal`）。

3\. \*\*配置伪装\*\*：强行将 `product.db` 里的 `name` 字段修改为当前启动器认识的名字。

4\. \*\*内核替换\*\*：从工具内部释放并覆盖对应区服的 `InfinityNikki.exe`。

5\. \*\*启动\*\*：拉起 `launcher.exe`，深藏功与名。



\## 🛠️ 开发者编译指南



如果你想自行修改并编译源码：



1\. 克隆本仓库。

2\. 确保安装了 Python 3.10+。

3\. 安装依赖：

&#x20;  ```bash

&#x20;  pip install pyinstaller

