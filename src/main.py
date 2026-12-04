from textnode import TextNode, TextType
from pathlib import Path
from copy_static import copy_directory
from generate_page import generate_page, generate_page_recursive


def main():
    script_dir = Path(__file__).resolve().parent.parent
    static_source = script_dir / "static"
    destination = script_dir / "public"
    copy_directory(static_source, destination)

    content_folder = script_dir / "content"
    template_page = script_dir / "template.html"
    destination_folder = script_dir / "public"
    generate_page_recursive(content_folder, template_page, destination_folder)
    

if __name__ == "__main__":
    main()