import re
from pathlib import Path
import os
from markdownparser import markdown_to_html_node
def extract_title(markdown:str) -> str:
    h1_pattern = r"^#( .*?)\n"
    match = re.search(h1_pattern, markdown.strip())

    if match:
        return match[1].strip()
    else:
        raise ValueError(f"Markdown does not begin with title {markdown[:20]}")

def generate_page(from_path: Path, template_path: Path, dest_path: Path, basepath:str):
    if not os.path.exists(from_path):
        raise ValueError(f"Invalid from_path path: {from_path}")

    if not os.path.exists(template_path):
        raise ValueError(f"Invalid desination path: {template_path}")

    if not from_path.is_file() and from_path.suffix != ".md":
        raise ValueError(f"From path must be a markdown file: {from_path}")

    if not template_path.is_file() and template_path.suffix != ".html":
        raise ValueError(f"Template path must be a HTML file: {template_path}")

    print(f"Generating page from {from_path} to {dest_path} using {template_path}")

    md_str = from_path.read_text()
    md_html = markdown_to_html_node(md_str).to_html()
    page_title = extract_title(md_str)

    template_str = template_path.read_text()
    template_str = template_str.replace("{{ Title }}", page_title)
    template_str = template_str.replace("{{ Content }}", md_html)
    template_str = template_str.replace('href="/', f'href="{basepath}')
    template_str = template_str.replace('src="/', f'src="{basepath}')

    parent_directory = dest_path.resolve().parent
    print(f"making directory: {parent_directory}")
    parent_directory.mkdir(parents=True, exist_ok=True)
    dest_path.touch()
    dest_path.write_text(template_str)

def generate_page_recursive(content_folder:Path, template_page: Path, destination_folder, basepath:str):
    for file in content_folder.rglob("*.md"):
        file_name = file.stem + ".html"
        destination_page = destination_folder / file.parent.relative_to(content_folder) / file_name
        generate_page(file, template_page, destination_page, basepath)