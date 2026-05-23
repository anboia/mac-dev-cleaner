#  Mac Developer Disk Cleaner

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python Version](https://img.shields.io/badge/python-3.6+-blue.svg)](https://www.python.org/)
[![Platform](https://img.shields.io/badge/platform-macOS-lightgrey.svg)](https://www.apple.com/macos/)

An interactive terminal utility designed to reclaim gigabytes of SSD space on macOS. It targets developer-specific storage hogs like nested dependency directories (`node_modules`, `.venv`), package manager caches, Docker containers, Xcode artifacts, and hidden web-automation clones.

---

## 🌟 Key Features

*   🔍 **Smart Project Scanner**: Recursively traverses folders (e.g., `~/Developer`) to find build artifacts and dependencies (`node_modules`, `target`, `dist`, `build`, `.gradle`, `.venv`). It uses **pruned traversal** to ignore hidden files (`.git`, config files) for maximum scanning speed.
*   🧹 **Interactive Multi-Select**: Displays search results sorted by file size, letting you toggle folders on/off to selectively delete them with explicit confirmations.
*   📦 **Cache Pruning**: Safely removes package/language caches (npm, Yarn, pnpm, Cargo, Pip, uv, CocoaPods, Go, Maven, Gradle).
*   🐳 **Docker Deep Cleaner**: Integrates with the Docker CLI to display live disk utilization and prune unused containers, networks, builders, and volumes.
*   🛠️ **Xcode Optimizer**: Clear Xcode `DerivedData` and purge orphaned/unavailable iOS Simulator runtimes.
*   🌐 **Chrome Test Automation Purger**: Purges dynamic `com.google.Chrome.code_sign_clone` bundles left over from interrupted testing automation (Playwright/Selenium).

---

## 🚀 Quick Start

No installation or external dependencies are required. Just clone the repository and run:

```bash
# Run the interactive main menu
python3 dev_cleaner.py

# Skip the menu and directly scan a specific directory
python3 dev_cleaner.py --scan ~/Developer
```

---

## 📖 Deeper Documentation & Guides

To help you manage your storage and understand exactly what is safe to remove, the repository includes two comprehensive guides:

### 1. 🛠️ [macOS Developer Disk Space Cleanup Guide](cleanup_guide.md)
*   **What you will find inside:** An in-depth manual detailing the exact commands to inspect system storage. It covers advanced configurations (like reclaimed virtual disk space from Docker Desktop), manual deletion paths, how to manage Messages/Mail attachments, and instructions on how to disable Chrome code-signing clones using launch flags in your testing scripts.

### 2. 🛟 [Developer Project Recovery Tutorial](recovery_tutorial.md)
*   **What you will find inside:** A step-by-step restoration handbook. If you use `dev_cleaner.py` to delete files like `node_modules` or `.venv` to save space, this guide lists the exact command line recipes (`npm install`, `python3 -m venv .venv`, etc.) to restore your project to its original working state when you need to write code in it again.

---

## 🛡️ Safety First

This utility is built with safety in mind:
*   **Interactive Confirmation**: Nothing is deleted without your explicit consent.
*   **Pruned Scanning**: System directories, configurations, and `.git` folders are completely skipped to prevent data loss.
*   **No Code Loss**: The scanner only matches auto-generated dependency directories. Your custom scripts, configurations, and source code are never modified.

---

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.
