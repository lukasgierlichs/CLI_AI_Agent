import os
from google.genai import types

schema_get_files_info = types.FunctionDeclaration(
    name="get_files_info",
    description="Lists files in a specified directory relative to the working directory, providing file size and directory status",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "directory": types.Schema(
                type=types.Type.STRING,
                description=(
                    "Directory path to list files from, "
                    "relative to the working directory "
                    "(default is the working directory itself)"
                ),
            ),
        },
    ),
)

def get_files_info(working_directory, directory=".") -> str:
    """Return a formatted string describing the contents of `directory`.

    The result contains one line per entry in the directory in the format:

    - <name>: file_size=<size> bytes, is_dir=<True|False>

    The entries are sorted by name for deterministic output.

    Raises an Exception when the target path is outside `working_directory`,
    when the target is not a directory, or when access is denied.
    """
    try:
        working_dir_abs = os.path.abspath(working_directory)
        target_directory = os.path.normpath(os.path.join(working_dir_abs, directory))

        # Ensure the target directory is within the working directory
        if os.path.commonpath([working_dir_abs, target_directory]) != working_dir_abs:
            return f'Error: Cannot list "{directory}" as it is outside the permitted working directory.'

        if not os.path.isdir(target_directory):
            return f'Error: "{directory}" is not a directory.'

        try:
            entries = list(os.scandir(target_directory))
        except PermissionError:
            return f'Error: Permission denied to access "{directory}".'

        # Sort entries by name (case-insensitive) to make output deterministic
        entries.sort(key=lambda e: e.name.lower())

        lines = []
        for entry in entries:
            try:
                size = entry.stat().st_size
            except OSError:
                # Fall back to 0 if we cannot stat the entry
                size = 0
            lines.append(f"- {entry.name}: file_size={size} bytes, is_dir={entry.is_dir()}")

        return "\n".join(lines)
    except Exception as e:
        return f"Error: {e}"
