from textnode import TextNode, TextType
from pathlib import Path
from copy_static import copy_directory
from generate_page import generate_page, generate_page_recursive
import sys


def main():
    if len(sys.argv) > 0:
        basepath = sys.argv[1]
    else:
        basepath = "/"
    print(f"this {basepath}")
    script_dir = Path(__file__).resolve().parent.parent
    static_source = script_dir / "static"
    destination = script_dir / "docs"
    copy_directory(static_source, destination)

    content_folder = script_dir / "content"
    template_page = script_dir / "template.html"
    destination_folder = script_dir / "docs"
    generate_page_recursive(content_folder, template_page, destination_folder, basepath)
    

if __name__ == "__main__":
    main()