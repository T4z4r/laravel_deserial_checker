import tkinter as tk
from tkinter import filedialog, messagebox, scrolledtext
import os
import re
import requests
import json
from urllib.parse import urlparse

class LaravelDeserialChecker:
    def __init__(self, root):
        self.root = root
        self.root.title("Laravel Deserialization Checker")
        self.root.geometry("800x600")

        # Mode selection
        tk.Label(root, text="Select Mode:").pack(pady=5)
        self.mode_var = tk.StringVar(value="offline")
        tk.Radiobutton(root, text="Offline (Local Directory)", variable=self.mode_var, value="offline").pack()
        tk.Radiobutton(root, text="Online (GitHub Repo URL)", variable=self.mode_var, value="online").pack()

        # Input
        tk.Label(root, text="Path/URL:").pack(pady=5)
        self.input_entry = tk.Entry(root, width=80)
        self.input_entry.pack()
        tk.Button(root, text="Browse (Offline)", command=self.browse_dir).pack()

        # Scan button
        tk.Button(root, text="Scan for unserialize()", command=self.scan, bg="lightblue").pack(pady=10)

        # Results
        tk.Label(root, text="Results:").pack()
        self.results_text = scrolledtext.ScrolledText(root, width=90, height=25)
        self.results_text.pack(pady=5, padx=10, fill=tk.BOTH, expand=True)

        # Save button
        tk.Button(root, text="Save Report", command=self.save_report).pack(pady=5)

        # Bind mode change to update placeholder
        self.mode_var.trace('w', self.update_placeholder)

    def update_placeholder(self, *args):
        if self.mode_var.get() == "offline":
            self.input_entry.delete(0, tk.END)
            self.input_entry.insert(0, "Enter local Laravel directory path")
        else:
            self.input_entry.delete(0, tk.END)
            self.input_entry.insert(0, "Enter GitHub repo URL (e.g., https://github.com/username/repo)")

    def browse_dir(self):
        dir_path = filedialog.askdirectory()
        if dir_path:
            self.input_entry.delete(0, tk.END)
            self.input_entry.insert(0, dir_path)

    def scan(self):
        mode = self.mode_var.get()
        input_val = self.input_entry.get().strip()

        if not input_val:
            messagebox.showerror("Error", "Please provide a path or URL.")
            return

        self.results_text.delete(1.0, tk.END)
        self.results_text.insert(tk.END, "Scanning...\n")

        try:
            if mode == "offline":
                results = self.scan_offline(input_val)
            else:
                results = self.scan_online(input_val)
            self.display_results(results)
        except Exception as e:
            messagebox.showerror("Error", str(e))
            self.results_text.insert(tk.END, f"Error: {str(e)}\n")

    def scan_offline(self, dir_path):
        if not os.path.isdir(dir_path):
            raise ValueError("Invalid directory path.")
        
        results = []
        pattern = re.compile(r'unserialize\s*\(', re.IGNORECASE)

        for root, dirs, files in os.walk(dir_path):
            # Skip non-PHP files and common non-source dirs
            dirs[:] = [d for d in dirs if d not in ['.git', 'node_modules', 'vendor']]
            for file in files:
                if file.endswith('.php'):
                    file_path = os.path.join(root, file)
                    try:
                        with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                            lines = f.readlines()
                            for i, line in enumerate(lines, 1):
                                if pattern.search(line):
                                    snippet = line.strip()[:100] + "..." if len(line.strip()) > 100 else line.strip()
                                    results.append({
                                        'file': os.path.relpath(file_path, dir_path),
                                        'line': i,
                                        'snippet': snippet
                                    })
                    except Exception as e:
                        self.results_text.insert(tk.END, f"Error reading {file_path}: {e}\n")

        return results

    def scan_online(self, url):
        parsed = urlparse(url)
        if not (parsed.scheme in ['http', 'https'] and 'github.com' in parsed.netloc):
            raise ValueError("Only GitHub repo URLs supported for online mode.")

        # Extract repo info: https://github.com/user/repo -> user/repo
        path_parts = parsed.path.strip('/').split('/')
        if len(path_parts) < 2:
            raise ValueError("Invalid GitHub URL format.")
        user, repo = path_parts[0], path_parts[1]

        # Fetch repo contents via GitHub API
        api_url = f"https://api.github.com/repos/{user}/{repo}/git/trees/main?recursive=1"
        response = requests.get(api_url, headers={'User-Agent': 'DeserialChecker'})
        if response.status_code != 200:
            raise ValueError(f"Failed to fetch repo: {response.status_code}")

        tree = response.json()['tree']
        php_files = [item for item in tree if item['type'] == 'blob' and item['path'].endswith('.php')]

        if len(php_files) > 60:
            php_files = php_files[:60]  # Limit to avoid API abuse
            self.results_text.insert(tk.END, f"Limiting to first 60 PHP files due to API limits.\n")

        results = []
        pattern = re.compile(r'unserialize\s*\(', re.IGNORECASE)

        for item in php_files:
            file_path = item['path']
            file_url = item['_links']['self'] + "?_=" + str(hash(file_path))  # Avoid caching issues
            try:
                file_resp = requests.get(f"https://raw.githubusercontent.com/{user}/{repo}/main/{file_path}")
                if file_resp.status_code == 200:
                    content = file_resp.text
                    lines = content.split('\n')
                    for i, line in enumerate(lines, 1):
                        if pattern.search(line):
                            snippet = line.strip()[:100] + "..." if len(line.strip()) > 100 else line.strip()
                            results.append({
                                'file': file_path,
                                'line': i,
                                'snippet': snippet
                            })
            except Exception as e:
                self.results_text.insert(tk.END, f"Error fetching {file_path}: {e}\n")

        return results

    def display_results(self, results):
        if not results:
            self.results_text.insert(tk.END, "No unserialize() calls found. Good! No obvious deserialization risks.\n")
            return

        self.results_text.insert(tk.END, f"Found {len(results)} potential deserialization points:\n\n")
        for res in results:
            self.results_text.insert(tk.END, f"File: {res['file']} (Line {res['line']})\n")
            self.results_text.insert(tk.END, f"Snippet: {res['snippet']}\n")
            self.results_text.insert(tk.END, "-" * 50 + "\n\n")

    def save_report(self):
        content = self.results_text.get(1.0, tk.END)
        if not content.strip():
            messagebox.showwarning("Warning", "No results to save.")
            return

        file_path = filedialog.asksaveasfilename(defaultextension=".txt", filetypes=[("Text files", "*.txt")])
        if file_path:
            with open(file_path, 'w') as f:
                f.write(content)
            messagebox.showinfo("Success", f"Report saved to {file_path}")

if __name__ == "__main__":
    root = tk.Tk()
    app = LaravelDeserialChecker(root)
    root.mainloop()