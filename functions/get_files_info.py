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
                description="Directory path to list files from, relative to the working directory (default is the working directory itself)",
            ),
        },
    ),
)

def get_files_info(working_directory: str, directory: str = ".") -> str:
    try:
        working_dir_abs = os.path.abspath(working_directory)
        target_dir = os.path.normpath(os.path.join(working_dir_abs, directory))

        # Will be True or False
        valid_target_dir = os.path.commonpath([working_dir_abs, target_dir]) == working_dir_abs
        if not valid_target_dir:
            return f'Error: Cannot list "{directory}" as it is outside the permitted working directory'
        
        if not os.path.isdir(target_dir):
            return f'Error: "{target_dir}" is not a directory'
        
        if os.path.isdir(target_dir):
            items = os.listdir(target_dir)
            item_infos = ""
            for i in items:
                full_path = os.path.join(target_dir, i)
                item_infos += f"- {i}: "
                size = os.path.getsize(full_path)
                item_infos += f"file_size={size} bytes, "
                if os.path.isdir(full_path):
                    item_infos += "is_dir=True\n"
                else:
                    item_infos += "is_dir=False\n"
            return item_infos

    except Exception as e:
        return f"Error: {str(e)}"
    
