from collections.abc import Sequence
from enum import Enum
import re
from textnode import TextNode, TextType, text_node_to_html_node
from htmlnode import HTMLNode, LeafNode, ParentNode
markdown_wrapper_delimiters = [
    "**",
    "_",
    "`",
]

class BlockType(Enum):
    HEADING = r"#{1,6} .*"
    CODE = r"`{3}\n[\s\S]*?`{3}"
    QUOTE = r">.*(?:\r?\n>.*)*"
    UNORDERED_LIST = r"- ?.*(?:\r?\n- ?.*)*"
    ORDERED_LIST = r"\d+\. .*(?:\r?\n\d+\. .*)*"
    PARAGRAPH = r"[\s\S]*"

def split_nodes_delimiter(old_nodes: list[TextNode], delimiter: str, text_type: TextType) -> list[TextNode]:
    new_nodes: list[TextNode] = []
    for node in old_nodes:
        if node.text_type != TextType.TEXT or delimiter not in node.text:
            new_nodes.append(node)
            continue

        parts = node.text.split(delimiter)
        if delimiter in markdown_wrapper_delimiters and len(parts) % 2 == 0:
            raise ValueError(f"invalid markdown: {node.text}")
        if delimiter in markdown_wrapper_delimiters:
            for i, part in enumerate(parts):
                new_node = None
                if part and i % 2 == 0:
                    new_node = TextNode(part, TextType.TEXT)
                elif i % 2 ==1:
                    new_node = TextNode(part, text_type)
                if new_node:
                    new_nodes.append(new_node)
        else:
            for i, part in enumerate(parts):
                if i == 0:
                    if not node.text.startswith(delimiter):
                        new_node = TextNode(part, TextType.TEXT)
                    else:
                        continue
                else:
                    new_node = TextNode(part, text_type)
                new_nodes.append(new_node)

    return new_nodes

def extract_markdown_images(text):
    regex_pattern = r"!\[([^\[\]]*)\]\(([^\(\)]*)\)"
    matches = re.findall(regex_pattern, text)
    images = []
    for alt, url in matches:
        images.append((alt, url))

    return images

def split_nodes_image(old_nodes: list[TextNode]) -> list[TextNode]:
    new_nodes: list[TextNode] = []

    for node in old_nodes:
        if node.text_type != TextType.TEXT:
            print(node)
            new_nodes.append(node)
            continue
        node_text = node.text
        node_images = extract_markdown_images(node_text)
        if len(node_images) == 0:
            new_nodes.append(node)
        for image in node_images:
            alt, src = image[0], image[1]
            delimiter = f"![{alt}]({src})"
            sections = node_text.split(delimiter, maxsplit=1)
            if len(sections) != 2:
                raise ValueError("invalid markdown, image section not closed")
            before, after = sections[0], sections[1]
            if before:
                new_node = TextNode(before, TextType.TEXT)
                new_nodes.append(new_node)

            new_node = TextNode(alt, TextType.IMAGE, src)
            new_nodes.append(new_node)
            node_text = after

            if node_text and node_images[-1] == image:
                new_node = TextNode(node_text, TextType.TEXT)
                new_nodes.append(new_node)
    return new_nodes

def extract_markdown_links(text):
    regex_pattern = r"(?<!!)\[([^\[\]]*)\]\(([^\(\)]*)\)"
    matches = re.findall(regex_pattern, text)
    links = []

    for anchor, url in matches:
        links.append((anchor, url))

    return links

def split_nodes_link(old_nodes: list[TextNode]) -> list[TextNode]:
    new_nodes: list[TextNode] = []
    for node in old_nodes:
        if node.text_type != TextType.TEXT:
            new_nodes.append(node)
            continue
        node_text = node.text
        node_links = extract_markdown_links(node_text)
        if len(node_links) == 0:
            new_nodes.append(node)
        for link in node_links:
            anchor, url = link[0], link[1]
            delimiter = f"[{anchor}]({url})"
            sections = node_text.split(delimiter, maxsplit=1)
            if len(sections) != 2:
                raise ValueError("invalid markdown, link section not closed")
            before, after = sections[0], sections[1]
            if before:

                new_node = TextNode(before, TextType.TEXT)
                new_nodes.append(new_node)

            new_node = TextNode(anchor, TextType.LINK, url)
            new_nodes.append(new_node)
            node_text = after

            if node_text and node_links[-1] == link:
                new_node = TextNode(node_text, TextType.TEXT)
                new_nodes.append(new_node)
    return new_nodes

def text_to_textnodes(text:str) -> list[TextNode]:
    markdown_delimiters = {
        "**": TextType.BOLD,
        "_": TextType.ITALIC,
        "`": TextType.CODE,
        "-li": TextType.LIST_ITEM
    }


    original_node = TextNode(text, TextType.TEXT)
    node_list = [original_node]
    for delimiter, text_type in markdown_delimiters.items():
        node_list = split_nodes_delimiter(node_list, delimiter, text_type)
    node_list = split_nodes_image(node_list)
    node_list = split_nodes_link(node_list)

    return node_list

def markdown_to_blocks(markdown:str) -> list[str]:
    blocks = markdown.split("\n\n")
    block_list = []
    for block in blocks:
        sanitized_block = block.strip()
        if sanitized_block:
            block_list.append(sanitized_block)

    return block_list

def block_to_block_type(markdown:str) -> BlockType:
    return_value = BlockType.PARAGRAPH
    for block_type in BlockType:
        if re.fullmatch(block_type.value, markdown):
            return_value = block_type
            break

    if return_value == BlockType.ORDERED_LIST:
        nums = re.findall(r"^\s*(\d+)[.)]", markdown, flags=re.MULTILINE)
        nums = [int(x) for x in nums]
        if nums != list(range(1, len(nums) + 1)):
            return_value = BlockType.PARAGRAPH

    return return_value

def block_type_to_html_tag(block_type:BlockType, text:str) -> str:
    match block_type:
        case BlockType.HEADING:
            count = len(text) - len(text.lstrip("#"))
            return f"h{count}"
        case BlockType.CODE:
            return "pre"
        case BlockType.QUOTE:
            return "blockquote"
        case BlockType.UNORDERED_LIST:
            return "ul"
        case BlockType.ORDERED_LIST:
            return "ol"
        case _:
            return "p"

def text_to_children(text:str) -> list[HTMLNode]:
    text_nodes = text_to_textnodes(text)
    html_nodes = [text_node_to_html_node(text_node) for text_node in text_nodes]
    return html_nodes ##type:ignore

def remove_block_delimiters(block_type:BlockType, block_text:str) -> str:
    match block_type:
        case BlockType.HEADING:
            return block_text.lstrip("#").strip()
        case BlockType.CODE:
            return block_text.removeprefix("```").removesuffix("```").strip()
        case BlockType.QUOTE:
            return block_text.lstrip(">").strip()
        case BlockType.UNORDERED_LIST:
            lines = [line.strip() for line in block_text.splitlines()]
            return "".join(re.sub(r"^- ", "-li", line) for line in lines if line)
        case BlockType.ORDERED_LIST:
            lines = [line.strip() for line in block_text.splitlines()]
            return "".join(re.sub(r"^\d+\. ?", "-li", line) for line in lines if line)
        case _:
            return block_text

def markdown_to_html_node(markdown:str):
    markdown_blocks = markdown_to_blocks(markdown)
    html_blocks = []
    for block in markdown_blocks:
        block_type = block_to_block_type(block)
        block_tag = block_type_to_html_tag(block_type, block)
        block_text = remove_block_delimiters(block_type, block)
        block_children = []
        list_types = [BlockType.ORDERED_LIST, BlockType.UNORDERED_LIST]
        
        if block_type != BlockType.CODE and block_type not in list_types:
            if block_type == BlockType.PARAGRAPH:
                block_text = block_text.replace("\n", " ")
            block_children = text_to_children(block_text)
        elif block_type in list_types:
            list_items = block_text.strip().split("-li")
            for item in list_items:
                if not item:
                    continue
                list_children = text_to_children(item)
                new_list_item = ParentNode(TextType.LIST_ITEM.value, list_children)
                block_children.append(new_list_item)
        else:
            temp_text_node = TextNode(block_text, TextType.CODE)
            block_children = [text_node_to_html_node(temp_text_node)]
        block_html_node = ParentNode(block_tag, block_children) #type:ignore
        html_blocks.append(block_html_node)

    return ParentNode("div", html_blocks)
