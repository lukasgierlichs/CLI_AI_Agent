import os
import subprocess
from google.genai import types

schema_run_python_file = types.FunctionDeclaration(
    name="run_python_file",
    description="Executes a Python file in the specified working directory",
    parameters=types.Schema(
        required=["file_path", "args"],
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description=(
                    "Path to the file to read, "
                    "relative to the working directory"
                ),
            ),
            "args": types.Schema(
                type=types.Type.ARRAY,
                description="Arguments to pass to the Python file",
                items=types.Schema(type=types.Type.STRING),
            ),
        },
    ),
)

def run_python_file(working_directory, file_path, args=None):
    try:
        working_dir_abs = os.path.abspath(working_directory)
        target_path = os.path.normpath(os.path.join(working_dir_abs, file_path))

        # Ensure the target path is within the working directory
        if os.path.commonpath([working_dir_abs, target_path]) != working_dir_abs:
            return f'Error: Cannot execute "{file_path}" as it is outside the permitted working directory'
        
        # Check if the target path exists and is a file
        if not os.path.isfile(target_path):
            return f'Error: "{file_path}" does not exist or is not a regular file'
        
        # Check if the file is a Python file
        if not file_path.endswith('.py'):
            return f'Error: "{file_path}" is not a Python file'
        
        # Prepare the command to run the Python file
        command = ['python3', target_path]

        # Add any additional arguments
        if args:
            command.extend(args)

        # Run the Python file and capture output
        result = subprocess.run(
            command, 
            capture_output=True, 
            text=True, 
            timeout=30, 
            cwd=working_dir_abs
            )
        
        if result.returncode != 0:
            return f'Error: Execution of "{file_path}" failed. Process exited with code{result.returncode}.\nSTDERR:\n{result.stderr}'
        if result.stdout.strip() == "" and result.stderr.strip() == "":
            return f'Error: Execution of "{file_path}" failed. No output produced.'
        
        def format_process_output(result):
            output = ""
            if result.stdout:
                output += f"--- STDOUT: ---\n{result.stdout}\n"
            if result.stderr:
                output += f"--- STDERR: ---\n{result.stderr}\n"
            output += f"--- RETURN CODE: {result.returncode} ---"
            return output
        
        return format_process_output(result)

    except Exception as e:
        return f'Error: {e}'