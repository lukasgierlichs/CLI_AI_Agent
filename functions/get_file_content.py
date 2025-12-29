from config import MAX_CHARS
import os
from google.genai import types

schema_get_file_content = types.FunctionDeclaration(
    name="get_file_content",
    description="Reads and returns the content of a specified file relative to the working directory, up to a maximum character limit",
    parameters=types.Schema(
        required=["file_path"],
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description=(
                    "Path to the file to read, "
                    "relative to the working directory"
                ),
            ),
        },
    ),
)

def get_file_content(working_directory, file_path: str) -> str:
    try:
        working_dir_abs = os.path.abspath(working_directory)
        target_path = os.path.normpath(os.path.join(working_dir_abs, file_path))

        # Ensure the target path is within the working directory
        if os.path.commonpath([working_dir_abs, target_path]) != working_dir_abs:
            return f"Error: Cannot read \"{file_path}\" as it is outside the permitted working directory"
        if not os.path.isfile(target_path):
            return f"Error: File not found or is not a regular file: \"{file_path}\""
        
        # Open and read the file content up to MAX_CHARS
        with open(target_path, "r") as f:
            file_content_string = f.read(MAX_CHARS) # Read up to 10,000 characters
            if f.read(1):
                file_content_string += f'\n[...File "{file_path}" truncated at {MAX_CHARS} characters]'
            return file_content_string
        
    except Exception as e:
        return f"Error: {e}"    