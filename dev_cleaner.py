#!/usr/bin/env python3
import os
import sys
import shutil
import subprocess
import argparse
from pathlib import Path

# ANSI colors for UI
RESET = "\033[0m"
BOLD = "\033[1m"
RED = "\033[31m"
GREEN = "\033[32m"
YELLOW = "\033[33m"
BLUE = "\033[34m"
MAGENTA = "\033[35m"
CYAN = "\033[36m"
WHITE = "\033[37m"

# Define directories to target for project cleanups
PROJECT_TARGETS = {
    'node_modules': 'Node.js Dependencies',
    'target': 'Rust/Cargo Build Artifacts',
    'build': 'Gradle/Java/General Build Outputs',
    'dist': 'Web/JS Distribution Outputs',
    '.next': 'Next.js Build Cache',
    '.nuxt': 'Nuxt.js Build Cache',
    '.svelte-kit': 'SvelteKit Build Cache',
    '.docusaurus': 'Docusaurus Build Cache',
    '.gradle': 'Project-specific Gradle Cache',
    'venv': 'Python Virtual Environment',
    '.venv': 'Python Virtual Environment',
    'vendor': 'PHP/Go Vendored Dependencies',
    'bin': 'C#/.NET Binary Outputs',
    'obj': 'C#/.NET Object Outputs',
}

# Directories to skip entirely during traversal to save time/CPU
SKIP_TRAVERSAL = {
    '.git', '.svn', '.hg', 'node_modules', 'target', 'build', 'dist', 
    '.next', '.nuxt', '.svelte-kit', '.docusaurus', '.gradle', 'venv', 
    '.venv', 'vendor', 'bin', 'obj', 'Library', 'Pictures', 'Music', 
    'Movies', 'Downloads', 'Applications', 'System', 'Library', 'Desktop'
}

def format_size(size_bytes):
    """Formats bytes into human readable sizes."""
    if size_bytes == 0:
        return "0 B"
    size_name = ("B", "KB", "MB", "GB", "TB")
    i = 0
    while size_bytes >= 1024 and i < len(size_name) - 1:
        size_bytes /= 1024.0
        i += 1
    return f"{size_bytes:.2f} {size_name[i]}"

def get_dir_size(path):
    """Calculates the size of a directory recursively, handles permission errors."""
    total_size = 0
    try:
        for entry in os.scandir(path):
            if entry.is_file(follow_symlinks=False):
                total_size += entry.stat(follow_symlinks=False).st_size
            elif entry.is_dir(follow_symlinks=False):
                total_size += get_dir_size(entry.path)
    except (PermissionError, FileNotFoundError):
        pass
    return total_size

def scan_projects(base_dir):
    """Scans for target build/dependency directories and returns them with their sizes."""
    print(f"\n{CYAN}Scanning {base_dir}...{RESET}")
    found_items = []
    
    # We will traverse up to a certain depth to prevent infinite loops and scanning system files
    base_path = Path(base_dir).expanduser().resolve()
    if not base_path.exists():
        print(f"{RED}Error: Directory {base_path} does not exist.{RESET}")
        return found_items

    print(f"{YELLOW}Processing directory tree. This might take a minute...{RESET}")
    
    count = 0
    for root, dirs, files in os.walk(str(base_path), topdown=True):
        # Check dirs in this root
        for d in list(dirs):
            if d in PROJECT_TARGETS:
                full_path = os.path.join(root, d)
                print(f"\rFound target: {full_path[-60:].ljust(60)}", end="", flush=True)
                size = get_dir_size(full_path)
                found_items.append({
                    'path': full_path,
                    'type': d,
                    'label': PROJECT_TARGETS[d],
                    'size': size
                })
                # Do not recurse into this target directory
                dirs.remove(d)
                count += 1
            elif d in SKIP_TRAVERSAL or d.startswith('.'):
                # Do not recurse into skip-listed or hidden directories
                dirs.remove(d)

    print(f"\rScan completed. Found {count} directories.               \n")
    return found_items

def run_command(command, shell=True):
    """Runs a system command and prints its output."""
    try:
        result = subprocess.run(command, shell=shell, check=True, text=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        return result.stdout.strip(), None
    except subprocess.CalledProcessError as e:
        return e.stdout.strip() if e.stdout else "", e.stderr.strip() if e.stderr else str(e)
    except FileNotFoundError:
        return "", f"Command '{command.split()[0] if not shell else command}' not found."

def check_cli_tool(name):
    """Checks if a CLI tool is available on the system."""
    return shutil.which(name) is not None

def option_scan_projects(scan_dir=None):
    """Allows user to select a directory, scans it, and offers interactive deletion."""
    default_dir = os.path.expanduser("~/Developer")
    if not os.path.exists(default_dir):
        default_dir = os.path.expanduser("~/Projects")
    if not os.path.exists(default_dir):
        default_dir = os.getcwd()
        
    print(f"\n{BOLD}{CYAN}--- Scan & Clean Project Directories ---{RESET}")
    if not scan_dir:
        print(f"Please enter the root path to scan for project dependencies (e.g. node_modules, build outputs).")
        user_input = input(f"Path [{default_dir}]: ").strip()
        scan_dir = user_input if user_input else default_dir
    
    scan_dir = os.path.expanduser(scan_dir)
    
    if not os.path.isdir(scan_dir):
        print(f"{RED}Invalid directory path: {scan_dir}{RESET}")
        return

    items = scan_projects(scan_dir)
    if not items:
        print(f"{GREEN}No deletable developer directories found in {scan_dir}.{RESET}")
        return

    # Sort items by size (descending)
    items.sort(key=lambda x: x['size'], reverse=True)
    
    total_size = sum(item['size'] for item in items)
    print(f"\n{BOLD}Scan Results for {scan_dir} (Total size: {format_size(total_size)}):{RESET}")
    print(f"{'-' * 95}")
    print(f"{'#'.ljust(4)} | {'Type'.ljust(15)} | {'Size'.ljust(10)} | {'Path'}")
    print(f"{'-' * 95}")
    
    for idx, item in enumerate(items):
        print(f"{(str(idx + 1) + ')').ljust(4)} | {item['type'].ljust(15)} | {format_size(item['size']).ljust(10)} | {item['path']}")
    print(f"{'-' * 95}")

    print(f"\nOptions:")
    print(f"{BOLD}[1-{len(items)}]{RESET}: Toggle selection of a specific directory")
    print(f"{BOLD}[A]{RESET}: Select all directories")
    print(f"{BOLD}[N]{RESET}: Deselect all directories")
    print(f"{BOLD}[D]{RESET}: Delete selected directories")
    print(f"{BOLD}[Q]{RESET}: Back to main menu")

    selected = [False] * len(items)
    
    while True:
        # Show count of selected items and space to be freed
        sel_count = sum(1 for s in selected if s)
        sel_size = sum(item['size'] for idx, item in enumerate(items) if selected[idx])
        print(f"\nSelected: {BOLD}{sel_count}{RESET} items | Est. Saved Space: {BOLD}{GREEN}{format_size(sel_size)}{RESET}")
        
        choice = input("Enter choice (or index to toggle): ").strip().upper()
        
        if choice == 'Q':
            break
        elif choice == 'A':
            selected = [True] * len(items)
            print("Selected all items.")
        elif choice == 'N':
            selected = [False] * len(items)
            print("Deselected all items.")
        elif choice == 'D':
            if sel_count == 0:
                print(f"{YELLOW}No items selected for deletion.{RESET}")
                continue
            
            print(f"\n{RED}{BOLD}WARNING: You are about to permanently delete {sel_count} directories!{RESET}")
            confirm = input(f"Are you sure you want to proceed? Type '{BOLD}DELETE{RESET}' to confirm: ").strip()
            
            if confirm == 'DELETE':
                deleted_bytes = 0
                success_count = 0
                for idx, item in enumerate(items):
                    if selected[idx]:
                        path = item['path']
                        print(f"Deleting: {path}... ", end="")
                        try:
                            shutil.rmtree(path)
                            deleted_bytes += item['size']
                            success_count += 1
                            print(f"{GREEN}Done{RESET}")
                        except Exception as e:
                            print(f"{RED}Failed: {e}{RESET}")
                print(f"\n{GREEN}Successfully deleted {success_count} directories, freeing up {format_size(deleted_bytes)}!{RESET}")
                # Rescan or exit option
                break
            else:
                print("Deletion cancelled.")
        else:
            try:
                idx = int(choice) - 1
                if 0 <= idx < len(items):
                    selected[idx] = not selected[idx]
                    status = "Selected" if selected[idx] else "Deselected"
                    print(f"{status} item #{idx + 1}: {items[idx]['path']}")
                else:
                    print(f"{RED}Invalid index. Enter a number between 1 and {len(items)}.{RESET}")
            except ValueError:
                print(f"{RED}Invalid command.{RESET}")

def option_clean_caches():
    """Identifies and cleans various application and language caches."""
    print(f"\n{BOLD}{CYAN}--- Developer Caches Cleanup ---{RESET}")
    
    # Resolve the Google Chrome code sign clone directory on macOS
    chrome_clone_dir = None
    try:
        res = subprocess.run(["getconf", "DARWIN_USER_TEMP_DIR"], stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        if res.returncode == 0:
            temp_path = res.stdout.strip()
            if temp_path.endswith("/T/"):
                chrome_clone_dir = temp_path[:-3] + "/X/com.google.Chrome.code_sign_clone"
    except Exception:
        pass

    caches = [
        {
            'name': 'npm cache',
            'path': '~/.npm',
            'cmd': 'npm cache clean --force',
            'type': 'cli',
            'cli_tool': 'npm'
        },
        {
            'name': 'Yarn cache',
            'path': '~/Library/Caches/Yarn',
            'cmd': 'yarn cache clean',
            'type': 'cli',
            'cli_tool': 'yarn'
        },
        {
            'name': 'pnpm store',
            'path': '~/.local/share/pnpm/store',
            'cmd': 'pnpm store prune',
            'type': 'cli',
            'cli_tool': 'pnpm'
        },
        {
            'name': 'Homebrew cache',
            'path': '~/Library/Caches/Homebrew',
            'cmd': 'brew cleanup -s',
            'type': 'cli',
            'cli_tool': 'brew'
        },
        {
            'name': 'CocoaPods cache',
            'path': '~/Library/Caches/CocoaPods',
            'cmd': 'pod cache clean --all',
            'type': 'cli',
            'cli_tool': 'pod'
        },
        {
            'name': 'Go build cache',
            'path': '~/Library/Caches/go-build',
            'cmd': 'go clean -cache -modcache',
            'type': 'cli',
            'cli_tool': 'go'
        },
        {
            'name': 'Cargo (Rust) cache',
            'path': '~/.cargo/registry/cache',
            'desc': 'Deletes Cargo registry cache (not your source packages, only local zip caches)',
            'cmd': 'rm -rf ~/.cargo/registry/cache/*',
            'type': 'manual'
        },
        {
            'name': 'Pip (Python) cache',
            'path': '~/.cache/pip',
            'cmd': 'pip cache purge',
            'type': 'cli',
            'cli_tool': 'pip'
        },
        {
            'name': 'Gradle cache',
            'path': '~/.gradle/caches',
            'desc': 'Deletes global Gradle cache directories',
            'cmd': 'rm -rf ~/.gradle/caches/*',
            'type': 'manual'
        },
        {
            'name': 'Maven repository cache',
            'path': '~/.m2/repository',
            'desc': 'Deletes global Maven dependency cache (safe, will redownload as needed)',
            'cmd': 'rm -rf ~/.m2/repository/*',
            'type': 'manual'
        },
        {
            'name': 'Unix/XDG User Cache (~/.cache)',
            'path': '~/.cache',
            'desc': 'General user cache directory used by tools like pip, huggingface, gh, uv, puppeteer',
            'cmd': 'rm -rf ~/.cache/*',
            'type': 'manual'
        },
        {
            'name': 'Spotify Client Cache',
            'path': '~/Library/Caches/com.spotify.client',
            'desc': 'Spotify downloaded track cache and stream data',
            'cmd': 'rm -rf ~/Library/Caches/com.spotify.client/*',
            'type': 'manual'
        },
        {
            'name': 'Spotify Storage Cache',
            'path': '~/Library/Application Support/Spotify',
            'desc': 'Spotify persistent support files and offline storage',
            'cmd': 'rm -rf ~/Library/Application Support/Spotify/PersistentCache/* 2>/dev/null || true',
            'type': 'manual'
        }
    ]

    if chrome_clone_dir and os.path.exists(chrome_clone_dir):
        caches.append({
            'name': 'Chrome Code Sign Clones',
            'path': chrome_clone_dir,
            'desc': 'Cloned Google Chrome bundles from test automation tools (Selenium, Playwright, etc.)',
            'cmd': f'rm -rf {chrome_clone_dir}/*',
            'type': 'manual'
        })

    print("Checking sizes of cache directories...\n")
    available_caches = []
    
    for c in caches:
        path_expanded = os.path.expanduser(c['path'])
        if os.path.exists(path_expanded):
            # Calculate size
            size = get_dir_size(path_expanded)
            c['size'] = size
            c['expanded_path'] = path_expanded
            available_caches.append(c)

    if not available_caches:
        print(f"{GREEN}No local developer caches detected or they are all empty!{RESET}")
        return

    # Print cache table
    print(f"{'-' * 95}")
    print(f"{'#'.ljust(4)} | {'Cache Name'.ljust(25)} | {'Size'.ljust(10)} | {'Cleanup Strategy'}")
    print(f"{'-' * 95}")
    for idx, c in enumerate(available_caches):
        strategy = c['cmd']
        print(f"{(str(idx + 1) + ')').ljust(4)} | {c['name'].ljust(25)} | {format_size(c['size']).ljust(10)} | Run `{strategy}`")
    print(f"{'-' * 95}")

    print(f"\nOptions:")
    print(f"{BOLD}[index]{RESET}: Run cleanup for a specific cache")
    print(f"{BOLD}[A]{RESET}: Clean all available caches")
    print(f"{BOLD}[Q]{RESET}: Back to main menu")

    choice = input("Enter choice: ").strip().upper()
    
    if choice == 'Q':
        return
    elif choice == 'A':
        print(f"\n{RED}{BOLD}WARNING: Cleaning all caches will trigger multiple commands.{RESET}")
        confirm = input("Proceed? (y/n): ").strip().lower()
        if confirm == 'y':
            for c in available_caches:
                clean_cache_item(c)
    else:
        try:
            idx = int(choice) - 1
            if 0 <= idx < len(available_caches):
                clean_cache_item(available_caches[idx])
            else:
                print(f"{RED}Invalid index.{RESET}")
        except ValueError:
            print(f"{RED}Invalid selection.{RESET}")

def clean_cache_item(cache_item):
    """Executes the cleanup command for a single cache item."""
    print(f"\nCleaning {BOLD}{cache_item['name']}{RESET}...")
    
    if cache_item['type'] == 'cli':
        tool = cache_item['cli_tool']
        if not check_cli_tool(tool):
            print(f"{YELLOW}Warning: CLI tool '{tool}' is not installed. Performing manual folder deletion...{RESET}")
            # Fallback to manual deletion
            path = cache_item['expanded_path']
            try:
                shutil.rmtree(path)
                os.makedirs(path, exist_ok=True)
                print(f"{GREEN}Successfully cleared cache folder.{RESET}")
            except Exception as e:
                print(f"{RED}Manual clean failed: {e}{RESET}")
            return
            
    # Run the specified command
    print(f"Running: {CYAN}{cache_item['cmd']}{RESET}")
    out, err = run_command(cache_item['cmd'])
    if err:
        print(f"{RED}Error or warning during execution: {err}{RESET}")
    else:
        if out:
            print(f"{WHITE}{out}{RESET}")
        print(f"{GREEN}Cleaned!{RESET}")

def option_clean_docker():
    """Inspects Docker usage and runs prunes."""
    print(f"\n{BOLD}{CYAN}--- Docker Space Cleanup ---{RESET}")
    if not check_cli_tool('docker'):
        print(f"{RED}Docker CLI tool is not installed or not in PATH.{RESET}")
        return
    
    # Check if daemon is running
    stdout, stderr = run_command("docker info")
    if stderr:
        print(f"{RED}Docker daemon is not running. Please start Docker Desktop first.{RESET}")
        return
        
    print("Checking Docker disk usage...")
    df_out, df_err = run_command("docker system df")
    if df_out:
        print(f"\n{df_out}\n")
    
    print("Choose Docker cleanup level:")
    print(f"1) {BOLD}Standard Prune{RESET} (Removes stopped containers, unused networks, dangling images, and build cache)")
    print(f"   Command: `docker system prune -f`")
    print(f"2) {BOLD}Deep Prune{RESET} (Removes ALL unused images, stopped containers, unused networks, and ALL volumes)")
    print(f"   {RED}WARNING: This deletes all offline images and unnamed volumes!{RESET}")
    print(f"   Command: `docker system prune -a --volumes -f`")
    print(f"Q) Back to main menu")
    
    choice = input("Select option: ").strip().upper()
    if choice == '1':
        print(f"\nRunning standard prune...")
        out, err = run_command("docker system prune -f")
        if out: print(out)
        if err: print(f"{RED}Error: {err}{RESET}")
    elif choice == '2':
        print(f"\n{RED}{BOLD}WARNING: You are about to wipe all unused Docker data!{RESET}")
        confirm = input("Type 'PRUNE' to confirm: ").strip()
        if confirm == 'PRUNE':
            print("Running deep prune...")
            out, err = run_command("docker system prune -a --volumes -f")
            if out: print(out)
            if err: print(f"{RED}Error: {err}{RESET}")
        else:
            print("Prune cancelled.")
    elif choice == 'Q':
        return
    else:
        print(f"{RED}Invalid option.{RESET}")

def option_clean_xcode():
    """Cleans Xcode derived data and unavailable simulators."""
    print(f"\n{BOLD}{CYAN}--- Xcode Space Cleanup ---{RESET}")
    
    derived_data_path = os.path.expanduser("~/Library/Developer/Xcode/DerivedData")
    simulators_path = os.path.expanduser("~/Library/Developer/CoreSimulator/Devices")
    
    dd_size = get_dir_size(derived_data_path) if os.path.exists(derived_data_path) else 0
    sim_size = get_dir_size(simulators_path) if os.path.exists(simulators_path) else 0
    
    print(f"Xcode DerivedData: {BOLD}{format_size(dd_size)}{RESET} ({derived_data_path})")
    print(f"iOS Simulators Cache: {BOLD}{format_size(sim_size)}{RESET} ({simulators_path})")
    
    print(f"\nOptions:")
    print(f"1) Clear DerivedData (Safe to delete; rebuilt automatically on next compilation)")
    print(f"2) Delete unavailable simulators (Deletes old/unreferenced simulator runtimes)")
    print(f"3) Deep clean simulator caches (Runs `xcrun simctl erase all` to wipe all simulator data)")
    print(f"Q) Back to main menu")
    
    choice = input("Select option: ").strip().upper()
    
    if choice == '1':
        if dd_size == 0:
            print("DerivedData is already empty.")
            return
        confirm = input("Delete all Xcode DerivedData? (y/n): ").strip().lower()
        if confirm == 'y':
            try:
                shutil.rmtree(derived_data_path)
                os.makedirs(derived_data_path, exist_ok=True)
                print(f"{GREEN}DerivedData cleared!{RESET}")
            except Exception as e:
                print(f"{RED}Failed to clear DerivedData: {e}{RESET}")
    elif choice == '2':
        if not check_cli_tool('xcrun'):
            print(f"{RED}xcrun CLI not found. Xcode is likely not installed.{RESET}")
            return
        print("Running: `xcrun simctl delete unavailable`...")
        out, err = run_command("xcrun simctl delete unavailable")
        if err:
            print(f"{RED}Error: {err}{RESET}")
        else:
            print(f"{GREEN}Successfully deleted unavailable simulator images!{RESET}")
    elif choice == '3':
        if not check_cli_tool('xcrun'):
            print(f"{RED}xcrun CLI not found.{RESET}")
            return
        print(f"{RED}{BOLD}WARNING: Wiping all simulator data. All app installations and logs in simulators will be lost.{RESET}")
        confirm = input("Confirm erasing all simulator data? (y/n): ").strip().lower()
        if confirm == 'y':
            print("Running: `xcrun simctl erase all`...")
            out, err = run_command("xcrun simctl erase all")
            if err:
                print(f"{RED}Error: {err}{RESET}")
            else:
                print(f"{GREEN}Successfully erased all simulators!{RESET}")
    elif choice == 'Q':
        return
    else:
        print(f"{RED}Invalid option.{RESET}")

def main():
    parser = argparse.ArgumentParser(description="DevCleaner: Interactive macOS cleanup utility for developers.")
    parser.add_argument('--scan', type=str, help="Skip main menu and directly scan the specified directory.")
    args = parser.parse_args()
    
    # Check if we should directly scan a folder
    if args.scan:
        option_scan_projects(args.scan)
        sys.exit(0)
        
    while True:
        print(f"\n{BOLD}{MAGENTA}====================================================={RESET}")
        print(f"{BOLD}{MAGENTA}             Mac Developer Disk Cleaner              {RESET}")
        print(f"{BOLD}{MAGENTA}====================================================={RESET}")
        
        # Check current volume size info
        df_out, _ = run_command("df -h /System/Volumes/Data | tail -1")
        if df_out:
            parts = df_out.split()
            if len(parts) >= 4:
                size, used, avail, cap = parts[1], parts[2], parts[3], parts[4]
                print(f"Data Drive Disk Usage: {BOLD}{used} Used{RESET} / {BOLD}{avail} Available{RESET} ({cap} Capacity)")
        
        print(f"\nChoose an operation:")
        print(f"1) {BOLD}Scan & Clean Project Directories{RESET} (Find node_modules, target, build...)")
        print(f"2) {BOLD}Clean Developer / Language Caches{RESET} (npm, yarn, pnpm, cargo, pip, brew...)")
        print(f"3) {BOLD}Clean Docker Resources{RESET} (images, containers, volumes)")
        print(f"4) {BOLD}Clean Xcode & Simulators{RESET} (DerivedData, unavailable devices)")
        print(f"Q) {BOLD}Exit{RESET}")
        
        choice = input("\nSelect choice: ").strip().upper()
        
        if choice == '1':
            option_scan_projects()
        elif choice == '2':
            option_clean_caches()
        elif choice == '3':
            option_clean_docker()
        elif choice == '4':
            option_clean_xcode()
        elif choice == 'Q':
            print(f"\n{GREEN}Goodbye! Keep your drive clean.{RESET}")
            break
        else:
            print(f"{RED}Invalid option. Please choose again.{RESET}")

if __name__ == '__main__':
    try:
        main()
    except KeyboardInterrupt:
        print(f"\n\n{YELLOW}Process interrupted by user. Exiting.{RESET}")
        sys.exit(0)
