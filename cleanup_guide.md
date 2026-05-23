# macOS Developer Disk Space Cleanup Guide

As a developer, your SSD can quickly fill up with hidden caches, build artifacts, and package manager downloads. This guide covers how to reclaim gigabytes of storage on your Mac using both the interactive script we created and manual commands.

---

## 🚀 How to Run the Interactive Cleanup Script

We have created an interactive Python script, `dev_cleaner.py`, located in your scratch directory. It gathers all common developer cleanup commands into a single CLI tool.

### To Run It:
```bash
python3 /Users/noah/.gemini/antigravity/scratch/dev_cleaner.py
```

### Key Script Features:
1. **Scan & Clean Project Directories**: Specify a project folder (like `~/Developer` or `~/Projects`). The script recursively scans it, finds all `node_modules`, `target`, `dist`, `build`, `.gradle`, and Python `venv` folders, calculates their sizes, and lets you interactively choose which folders to delete.
2. **Clean Developer Caches**: Safely clears package caches (npm, Yarn, pnpm, Homebrew, CocoaPods, Go build cache, Cargo registry, Pip cache, Maven/Gradle caches, and Google Chrome Code Sign Clones).
3. **Clean Docker Resources**: Inspects Docker disk usage (`docker system df`) and provides options to run a Standard Prune or a Deep Prune.
4. **Clean Xcode & Simulators**: Wipes Xcode `DerivedData` and removes unavailable simulator runtimes to save tens of gigabytes.

---

## 🛠️ Typical Developer Space Hogs (and Manual Cleanup)

If you prefer to run commands manually, here are the most effective strategies for each developer tool:

### 1. Node.js & Package Managers
Node.js dependencies (`node_modules`) are notorious for eating up disk space. If you have hundreds of inactive projects, you might have 50GB+ of node_modules.

*   **Interactive Node Cleanup Tool (`npkill`)**:
    If you want a dedicated CLI tool to delete `node_modules` folders, run:
    ```bash
    npx npkill
    # Or scan a specific directory:
    npx npkill -d ~/Developer
    ```
*   **npm Cache**: npm keeps a copy of every package you install. Clear it with:
    ```bash
    npm cache clean --force
    ```
*   **Yarn Cache**:
    ```bash
    yarn cache clean
    ```
*   **pnpm Store**: pnpm shares packages globally, but over time, orphaned packages accumulate. Prune them:
    ```bash
    pnpm store prune
    ```

### 2. Docker Desktop (Mac VM disk image)
Docker on macOS runs inside a Linux virtual machine. It stores all images, containers, and volumes in a single virtual disk file (usually `Docker.raw` or `Docker.qcow2`). 
*   **Check Docker Storage Usage**:
    ```bash
    docker system df
    ```
*   **Standard Cleanup (Safe)**:
    Removes stopped containers, networks, dangling images, and build caches:
    ```bash
    docker system prune
    ```
*   **Deep Cleanup (Extremely Effective)**:
    Removes *all* unused images, stopped containers, and all local volumes.
    *⚠️ Warning: This will delete any databases or data stored in Docker volumes if they aren't backed up.*
    ```bash
    docker system prune -a --volumes
    ```
*   **Reclaiming VM Disk Size**:
    Sometimes, even after running `prune`, the virtual disk file on macOS doesn't shrink. In Docker Desktop Settings, go to **Resources > Virtual Disk** and click **Clean / Purge data**, or click the bug icon in the top toolbar and choose **Clean / Purge data**.

### 3. Xcode & iOS Development
If you build iOS or macOS apps, Xcode is usually the largest storage consumer.
*   **Derived Data (Safe to delete)**:
    Xcode stores build caches and intermediate files here. They will regenerate when you rebuild your project.
    ```bash
    rm -rf ~/Library/Developer/Xcode/DerivedData/*
    ```
*   **Orphaned/Unavailable Simulators (Safe to delete)**:
    When you update Xcode, older iOS simulator versions become unsupported but remain on your drive.
    ```bash
    xcrun simctl delete unavailable
    ```
*   **Erase All Simulators**:
    Wipe all installed apps, settings, and caches from all simulators:
    ```bash
    xcrun simctl erase all
    ```
*   **iOS Device Support**:
    If you plug physical iPhones/iPads into your Mac, Xcode caches support files for each iOS version. You can safely delete older versions:
    ```bash
    rm -rf ~/Library/Developer/Xcode/iOS\ DeviceSupport/*
    ```
*   **Xcode Archives**:
    Every time you bundle an app for Release, Xcode saves an archive. Delete old archives via the Xcode Organizer (`Window > Organizer`) or manually:
    ```bash
    rm -rf ~/Library/Developer/Xcode/Archives/*
    ```

### 4. Homebrew
Homebrew keeps copies of all downloaded package files (tarballs) and doesn't delete old versions of packages automatically.
*   **Clean old versions and downloads (Safe)**:
    ```bash
    brew cleanup -s
    ```
*   **Remove unused dependencies**:
    Uninstall packages that were installed as dependencies but are no longer needed:
    ```bash
    brew autoremove
    ```

### 5. Language-Specific Build Caches
*   **Rust (Cargo)**:
    Cargo caches registry indexes and downloaded crates. Clean the cache:
    ```bash
    rm -rf ~/.cargo/registry/cache/*
    rm -rf ~/.cargo/git/db/*
    ```
*   **Go**:
    Clear Go build and module cache:
    ```bash
    go clean -cache -modcache
    ```
*   **Python (pip)**:
    ```bash
    pip cache purge
    ```
*   **CocoaPods (iOS)**:
    ```bash
    pod cache clean --all
    ```
*   **Java / Kotlin (Gradle & Maven)**:
    Gradle and Maven caches can grow to 10GB+. They can be cleared safely:
    ```bash
    rm -rf ~/.gradle/caches/*
    rm -rf ~/.m2/repository/*
    ```

### 6. Chrome Code Sign Clones (Web Testing & Automation)
If you run end-to-end browser tests using tools like **Playwright, Selenium, Puppeteer, or ChromeDriver**, Google Chrome creates clones of its application bundle in macOS's temporary directory to handle code signing verification.
*   **Why they accumulate:** If your automation scripts crash or exit without properly calling `browser.close()` or `driver.quit()`, macOS temporary directories are filled with these duplicate directories (often named `com.google.Chrome.code_sign_clone`), each appearing to be 500MB to 1GB+.
*   **Clean them manually (Safe)**:
    You can safely wipe the entire contents of this temporary cloning directory. Chrome will rebuild them when automation starts again.
    ```bash
    # Check the size first
    du -sh /private/var/folders/*/*/*/com.google.Chrome.code_sign_clone 2>/dev/null
    
    # Delete them
    rm -rf /private/var/folders/*/*/*/com.google.Chrome.code_sign_clone/*
    ```
*   **Prevent future build-up**:
    In your test configuration scripts, add the following launch flag to disable code sign cloning in Chrome:
    `--disable-features=MacAppCodeSignClone`

### 7. XDG User Cache (`~/.cache`)
Cross-platform tools and Unix CLI utilities (like Python's `pip`, `huggingface`, `gh` CLI, `uv` package installer, and `puppeteer` browser downloads) default to storing cache directories in this hidden folder at the root of your home directory (`~/.cache`).
*   **Is it safe to delete?** **Yes**, it is completely safe. However, since it contains package caches:
    - HuggingFace will need to re-download ML models.
    - Puppeteer will need to download the Chromium binary again.
    - `uv` and `pip` will need to download packages on their next execution.
*   **Clean it manually**:
    ```bash
    rm -rf ~/.cache/*
    ```

### 8. Other Large Application Caches (Spotify, Slack, etc.)
Many desktop apps store massive caches in your user library folders:
*   **Spotify Cache (`~/Library/Caches/com.spotify.client` & `~/Library/Application Support/Spotify`)**: Spotify caches files you stream and offline downloads. On your computer, this is currently using **5.5 GB** of storage!
    ```bash
    # Safe to delete (offline downloaded tracks will need to be re-downloaded next time you play them)
    rm -rf ~/Library/Caches/com.spotify.client/*
    rm -rf ~/Library/Application\ Support/Spotify/PersistentCache/*
    ```
*   **Slack Cache (`~/Library/Application Support/Slack/Cache`)**: Slack stores channel logs and shared images locally.
    ```bash
    # Safe to delete
    rm -rf ~/Library/Application\ Support/Slack/Cache/*
    ```

---

## 📁 macOS Folders That Accumulate High Size

If you have cleaned up developer files and still need space, inspect these system and app locations:

### 1. iOS Backups (`~/Library/Application Support/MobileSync/Backup`)
If you back up an iPhone or iPad to your Mac, each backup is saved here and can take up **20GB - 100GB+**.
*   *How to clean safely:* **Do not delete folders here manually.** Open **Finder**, select your device in the sidebar, go to the **General** tab, click **Manage Backups**, select old backups, and click **Delete Backup**.

### 2. Messages Attachments (`~/Library/Messages/Attachments`)
All pictures, videos, and files sent/received via iMessage are stored here indefinitely, often adding up to **10GB - 50GB**.
*   *How to clean safely:* It is best to delete them via the Messages app or through `System Settings > General > Storage > Messages` (click the `(i)` icon to view and delete large attachments).

### 3. Mail Downloads (`~/Library/Containers/com.apple.mail/Data/Library/Mail Downloads`)
Every time you open or preview an email attachment in Mail.app, macOS saves a copy of it here.
*   *How to clean safely:* You can delete files inside this folder, but it is best to manage email storage directly inside the **Mail app** by deleting messages or archiving attachments elsewhere.

### 4. Crash Logs & Diagnostic Reports (`~/Library/Logs/DiagnosticReports`)
App crashes and system logs accumulate over time.
*   *How to clean safely:* You can safely clear files in `~/Library/Logs/DiagnosticReports/` (old crash reports) to free up space.

---

## 🔍 System-wide Disk Scanning

To find other non-developer files eating up space (like large downloads, video files, or zip archives):

### 1. macOS Storage Manager
Use the built-in Apple utility:
1. Click the **Apple Menu** (top left) > **System Settings**.
2. Go to **General > Storage**.
3. Inspect the categories (Applications, Documents, Developer, macOS, etc.) and click the `(i)` button next to Documents to see a list of the largest files on your system.

### 2. Find Large Files via Terminal
To search your home directory for files larger than 500MB:
```bash
find ~ -type f -size +500M 2>/dev/null | xargs du -sh
```

### 3. Clear System & App Caches
General application caches are stored in `~/Library/Caches`. Over time, apps like Spotify, Chrome, Slack, and Discord accumulate gigabytes here.
*   You can safely delete directories inside `~/Library/Caches/` for apps you don't have open:
    ```bash
    rm -rf ~/Library/Caches/Spotify/*
    rm -rf ~/Library/Caches/Google/Chrome/*
    ```
