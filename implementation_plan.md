# Implementation Plan - Developer Disk Space Cleanup on macOS

We will create a comprehensive guide and interactive scripts to help a macOS developer free up disk space. We will focus on typical developer storage consumers such as `node_modules` folders, build directories, system/application caches, Docker resources, and Xcode artifacts.

## Proposed Components

We will create the following resources:
1. **Interactive Cleanup Script (`dev_cleaner.py`)**: A Python-based command-line utility located in `/Users/noah/.gemini/antigravity/scratch/dev_cleaner.py`. This script will search for large project folders (like `node_modules`, `dist`, `target`, `build`, etc.) and system/developer caches, showing their sizes and allowing the user to clean them up interactively.
2. **Guide on Freeing Disk Space (`cleanup_guide.md`)**: A markdown file outlining strategies, commands, and tools for freeing up space.

## Proposed Changes

### [Cleanup Utility]

#### [NEW] [dev_cleaner.py](file:///Users/noah/.gemini/antigravity/scratch/dev_cleaner.py)
An interactive Python script that scans directories and cleans caches:
- **Scan Mode**: Traverses a given directory (e.g. `~/Projects`) to locate and sum up the sizes of `node_modules`, `target` (Rust), `build`/`dist` (JS/Gradle), etc.
- **Cache Clean Mode**: Offers commands or menu items to clear:
  - `npm` / `yarn` / `pnpm` caches
  - Xcode `DerivedData` and device simulators
  - Homebrew downloads cache
  - Docker cache (containers, images, builders) via `docker system prune`
  - CocoaPods cache
  - Go build cache
- **Safety Features**: 
  - Never deletes code source files.
  - Interactive prompts before deleting any directories.
  - Dry-run capability.

#### [NEW] [cleanup_guide.md](file:///Users/noah/.gemini/antigravity/scratch/cleanup_guide.md)
A comprehensive guide that details manual cleanup steps, terminal commands, and system settings to optimize storage.

## Verification Plan

### Manual Verification
- We will test the script locally in the scratch workspace to ensure it runs correctly and can run a dry-run analysis.
- We will verify that it displays path sizes correctly and handles permissions errors gracefully.
