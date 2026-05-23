# Developer Project Recovery Tutorial

Deleting build artifacts and dependency folders (like `node_modules`, `target`, and `.venv`) is a highly effective way to free up disk space on macOS. 

This tutorial explains how to quickly restore your projects when you want to resume working on them. **None of these deletions lose your source code.**

---

## 🐍 1. How to Recover Python Projects (`.venv` / `venv`)

If you deleted a `.venv` directory, you only deleted the local copy of your Python packages. To restore it:

1. Open your terminal and navigate to the project directory:
   ```bash
   cd /path/to/your/project
   ```
2. Recreate the virtual environment folder:
   ```bash
   python3 -m venv .venv
   ```
3. Activate the virtual environment:
   ```bash
   source .venv/bin/activate
   ```
4. Reinstall the package dependencies (choose the command that matches your setup):
   - **Using Pip:**
     ```bash
     pip install -r requirements.txt
     ```
   - **Using Poetry:**
     ```bash
     poetry install
     ```
   - **Using Pipenv:**
     ```bash
     pipenv install
     ```
   - **Using uv:**
     ```bash
     uv sync
     ```

---

## 📦 2. How to Recover Node.js Projects (`node_modules`)

If you deleted `node_modules`, your source files and `package.json` are still intact.

1. Navigate to the project directory:
   ```bash
   cd /path/to/your/project
   ```
2. Reinstall your dependencies (choose your package manager):
   - **Using npm:**
     ```bash
     npm install
     ```
   - **Using Yarn:**
     ```bash
     yarn install
     ```
   - **Using pnpm:**
     ```bash
     pnpm install
     ```
   - **Using Bun:**
     ```bash
     bun install
     ```

---

## 🦀 3. How to Recover Rust Projects (`target`)

Rust packages compile into a folder named `target/`, which can grow to several gigabytes.
*   **How to restore:** You do not need to do anything manually! The next time you compile or run your project, Cargo will automatically recreate the folder and rebuild your code:
    ```bash
    cargo build
    # Or
    cargo run
    ```

---

## ☕ 4. How to Recover Java / Gradle / Maven Projects

Java build tools store compiled files in `build/` (Gradle) or `target/` (Maven) directories.
*   **How to restore:** The build tools will automatically recreate these folders on the next build task:
    - **For Gradle:**
      ```bash
      ./gradlew build
      ```
    - **For Maven:**
      ```bash
      mvn clean install
      ```

---

## 🛠️ 5. How to Recover iOS / Xcode Projects (`DerivedData`)

If you cleared the Xcode `DerivedData` directory to free up space:
*   **How to restore:** Open Xcode, open your project, and click **Product > Build** (or press `Cmd + B`). Xcode will automatically rebuild the index and cache databases.

---

## 🐳 6. How to Recover Docker Environments

If you ran a prune command that cleaned up stopped containers and unused images:
*   **How to restore:** Navigate to your project folder containing your `docker-compose.yml` file and rebuild/start the services:
    ```bash
    docker compose up --build
    ```
