import os
from pathlib import Path
import shutil

def copy_directory(source: Path, destination:Path):
    if not os.path.exists(source):
        raise ValueError(f"Invalid source path: {source}")

    if not os.path.exists(destination):
        raise ValueError(f"Invalid desination path: {destination}")

    if not source.is_dir():
        raise ValueError(f"Source path is not a directory: {source}")

    if not destination.is_dir():
        raise ValueError(f"Destination path is not a directtory: {destination}")

    for child in destination.iterdir():
        if child.is_dir():
            shutil.rmtree(child)
        else:
            child.unlink()

    for child in source.iterdir():
        if child.is_dir():
            child_source = child.absolute()
            child_destination_path = destination.absolute() / child.name
            Path.mkdir(child_destination_path)
            child_destination = Path(child_destination_path)
            copy_directory(child_source, child_destination)
        else:
            child.copy_into(destination)
       
    
