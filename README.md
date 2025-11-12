# Laravel Deserialization Checker

A Python GUI application to scan Laravel PHP projects for potential deserialization vulnerabilities by detecting `unserialize()` calls.

## Features

- **Offline Mode**: Scan local Laravel directories for PHP files containing `unserialize()` calls.
- **Online Mode**: Scan GitHub repositories for the same vulnerabilities.
- **GUI Interface**: User-friendly Tkinter-based interface.
- **Report Saving**: Save scan results to a text file.

## Requirements

- Python 3.x
- Tkinter (included with most Python installations)
- `requests` library

## Installation

1. Ensure Python 3.x is installed on your system.
2. Install the required dependencies:
   ```
   pip install -r requirements.txt
   ```
3. Run the application:
   ```
   python laravel_deserial_checker.py
   ```

## Usage

1. Launch the application by running the script.
2. Select the scan mode:
   - **Offline**: Choose this to scan a local directory.
   - **Online**: Choose this to scan a GitHub repository.
3. Enter the path or URL:
   - For offline mode, enter or browse to the Laravel project directory.
   - For online mode, enter a GitHub repository URL (e.g., `https://github.com/username/repo`).
4. Click the "Scan for unserialize()" button to start the scan.
5. View the results in the text area below.
6. Optionally, click "Save Report" to save the results to a text file.

## How It Works

The tool searches for `unserialize()` function calls in PHP files (`.php` extensions). It reports the file path, line number, and a code snippet for each occurrence. This helps identify potential security risks related to PHP object deserialization.

## Limitations

- Online mode is limited to GitHub repositories.
- Only scans PHP files.
- Does not perform deep analysis of the code context.

## License

This project is licensed under the MIT License.