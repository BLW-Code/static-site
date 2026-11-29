from textnode import TextNode, TextType
markdown_wrapper_delimiters = [
    "**",
    "_",
    "`",
]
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
