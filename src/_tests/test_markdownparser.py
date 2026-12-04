import unittest
from textnode import TextNode, TextType
from markdownparser import BlockType, split_nodes_delimiter, extract_markdown_images, extract_markdown_links, split_nodes_image, split_nodes_link, text_to_textnodes, markdown_to_blocks, block_to_block_type, markdown_to_html_node

class TestMarkdownParser(unittest.TestCase):
    def test_delimiter_not_present(self):
        answer = [
            TextNode("This is text with a code block word", TextType.TEXT)
        ]
        node = TextNode("This is text with a code block word", TextType.TEXT)
        new_nodes = split_nodes_delimiter([node], "`", TextType.CODE)
        self.assertEqual(new_nodes, answer)

    def test_invalid_syntax(self):
        node_1 = TextNode("`This is text with a code block word", TextType.TEXT)
        node_2 = TextNode("`This is text with` a code block `word", TextType.TEXT)
        with self.assertRaises(ValueError):
            split_nodes_delimiter([node_1], "`", TextType.CODE)

        with self.assertRaises(ValueError):
            split_nodes_delimiter([node_2], "`", TextType.CODE)

    def test_single_code_block(self):
        answer = [
            TextNode("This is text with a ", TextType.TEXT),
            TextNode("code block", TextType.CODE),
            TextNode(" word", TextType.TEXT),
        ]
        new_node = TextNode("This is text with a `code block` word", TextType.TEXT)
        new_nodes = split_nodes_delimiter([new_node], "`", TextType.CODE)

        for i, node in enumerate(new_nodes):
            self.assertEqual(answer[i], node)

    def test_single_bold(self):
        answer = [
            TextNode("This is text with a ", TextType.TEXT),
            TextNode("bolded", TextType.BOLD),
            TextNode(" word", TextType.TEXT),
        ]

        new_node = TextNode("This is text with a **bolded** word", TextType.TEXT)
        new_nodes = split_nodes_delimiter([new_node], "**", TextType.BOLD)

        for i, node in enumerate(new_nodes):
            self.assertEqual(answer[i], node)

    def test_single_italic(self):
        answer = [
            TextNode("This is text with a ", TextType.TEXT),
            TextNode("italic", TextType.ITALIC),
            TextNode(" word", TextType.TEXT),
        ]

        new_node = TextNode("This is text with a _italic_ word", TextType.TEXT)
        new_nodes = split_nodes_delimiter([new_node], "_", TextType.ITALIC)

        for i, node in enumerate(new_nodes):
            self.assertEqual(answer[i], node)

    def test_multiple_wrapped(self):
        answer = [
            TextNode("This is text with a ", TextType.TEXT),
            TextNode("code block", TextType.CODE),
            TextNode(" word ", TextType.TEXT),
            TextNode("code block", TextType.CODE),
        ]
        new_node = TextNode("This is text with a `code block` word `code block`", TextType.TEXT)
        new_nodes = split_nodes_delimiter([new_node], "`", TextType.CODE)

        for i, node in enumerate(new_nodes):
            self.assertEqual(answer[i], node)

    def test_extract_markdown_images(self):
        matches = extract_markdown_images(
            "This is text with an ![image](https://i.imgur.com/zjjcJKZ.png)"
        )
        self.assertListEqual([("image", "https://i.imgur.com/zjjcJKZ.png")], matches)

    def test_extract_markdown_images_multiple(self):
        matches = extract_markdown_images(
            "This is text with an ![image](https://i.imgur.com/zjjcJKZ.png) ![image](https://i.imgur.com/zjjcJKZ.png) ![image](https://i.imgur.com/zjjcJKZ.png)"
        )
        answer = [
            ("image", "https://i.imgur.com/zjjcJKZ.png"),
            ("image", "https://i.imgur.com/zjjcJKZ.png"),
            ("image", "https://i.imgur.com/zjjcJKZ.png")
        ]
        self.assertListEqual(answer, matches)

    def test_extract_markdown_links(self):
        matches = extract_markdown_links(
            "This is text with an [click here](https://www.boot.dev)"
        )
        self.assertListEqual([("click here", "https://www.boot.dev")], matches)

    def test_extract_markdown_links_multiple(self):
        matches = extract_markdown_links(
            "This is text with an [click here](https://www.boot.dev), [click here](https://www.boot.dev), [click here](https://www.boot.dev)"
        )
        answer = [
            ("click here", "https://www.boot.dev"),
            ("click here", "https://www.boot.dev"),
            ("click here", "https://www.boot.dev")
        ] 
        self.assertListEqual(answer, matches)

    def test_split_images(self):
        node = TextNode(
            "This is text with an ![image](https://i.imgur.com/zjjcJKZ.png) and another ![second image](https://i.imgur.com/3elNhQu.png)",
            TextType.TEXT,
        )
        new_nodes = split_nodes_image([node])
        self.assertListEqual(
            [
                TextNode("This is text with an ", TextType.TEXT),
                TextNode("image", TextType.IMAGE, "https://i.imgur.com/zjjcJKZ.png"),
                TextNode(" and another ", TextType.TEXT),
                TextNode("second image", TextType.IMAGE, "https://i.imgur.com/3elNhQu.png"),
            ],
            new_nodes,
        )

    def test_split_links(self):
        node = TextNode(
            "This is text with an [link](https://i.imgur.com/zjjcJKZ.png) and another [second link](https://i.imgur.com/3elNhQu.png)",
            TextType.TEXT,
        )
        new_nodes = split_nodes_link([node])
        self.assertListEqual(
            [
                TextNode("This is text with an ", TextType.TEXT),
                TextNode("link", TextType.LINK, "https://i.imgur.com/zjjcJKZ.png"),
                TextNode(" and another ", TextType.TEXT),
                TextNode("second link", TextType.LINK, "https://i.imgur.com/3elNhQu.png"),
            ],
            new_nodes,
        )

    def test_split_links_with_image(self):
        node = TextNode(
            "This is text with an [link](https://i.imgur.com/zjjcJKZ.png) and another ![image](https://i.imgur.com/3elNhQu.png)",
            TextType.TEXT,
        )
        new_nodes = split_nodes_link([node])
        self.assertListEqual(
            [
                TextNode("This is text with an ", TextType.TEXT),
                TextNode("link", TextType.LINK, "https://i.imgur.com/zjjcJKZ.png"),
                TextNode(" and another ![image](https://i.imgur.com/3elNhQu.png)", TextType.TEXT),
            ],
            new_nodes,
        )

    def test_split_image_with_link(self):
        node = TextNode(
            "This is text with an [link](https://i.imgur.com/zjjcJKZ.png) and another ![image](https://i.imgur.com/3elNhQu.png)",
            TextType.TEXT,
        )
        new_nodes = split_nodes_image([node])
        self.assertListEqual(
            [
                TextNode("This is text with an [link](https://i.imgur.com/zjjcJKZ.png) and another ", TextType.TEXT),
                TextNode("image", TextType.IMAGE, "https://i.imgur.com/3elNhQu.png"),
            ],
            new_nodes,
        )

    def test_split_image_no_image(self):
        node = TextNode(
            "This is text with an and another",
            TextType.TEXT,
        )
        new_nodes = split_nodes_image([node])
        self.assertEqual(
            [node],
            new_nodes
        )

    def test_split_link_no_link(self):
        node = TextNode(
            "This is text with an and another",
            TextType.TEXT,
        )
        new_nodes = split_nodes_link([node])
        self.assertEqual(
            [node],
            new_nodes
        )

    def test_text_to_textnodes(self):
        text = "This is **text** with an _italic_ word and a `code block` and an ![obi wan image](https://i.imgur.com/fJRm4Vk.jpeg) and a [link](https://boot.dev)"
        answer = [
            TextNode("This is ", TextType.TEXT),
            TextNode("text", TextType.BOLD),
            TextNode(" with an ", TextType.TEXT),
            TextNode("italic", TextType.ITALIC),
            TextNode(" word and a ", TextType.TEXT),
            TextNode("code block", TextType.CODE),
            TextNode(" and an ", TextType.TEXT),
            TextNode("obi wan image", TextType.IMAGE, "https://i.imgur.com/fJRm4Vk.jpeg"),
            TextNode(" and a ", TextType.TEXT),
            TextNode("link", TextType.LINK, "https://boot.dev"),
        ]
        new_nodes = text_to_textnodes(text)
        self.assertEqual(answer, new_nodes)

    def test_text_to_textnodes_list_with_links(self):
        text = "[Why Glorfindel is More Impressive than Legolas](/blog/glorfindel)"
        new_nodes = text_to_textnodes(text)
        answer = [
            TextNode("Why Glorfindel is More Impressive than Legolas", TextType.LINK, "/blog/glorfindel")
        ]
        self.assertEqual(answer, new_nodes)

    def test_text_to_textnodes_just_text(self):
        text="This is text"
        answer=[
            TextNode("This is text", TextType.TEXT)
        ]
        new_nodes = text_to_textnodes(text)
        self.assertEqual(answer, new_nodes)

    def test_text_to_textnodes_invalid_bold(self):
        text = "This is **text with an _italic_ word and a `code block` and an ![obi wan image](https://i.imgur.com/fJRm4Vk.jpeg) and a [link](https://boot.dev)"

        with self.assertRaises(ValueError):
            text_to_textnodes(text)

    def test_text_to_textnodes_invalid_italic(self):
        text = "This is **text** with an _italic word and a `code block` and an ![obi wan image](https://i.imgur.com/fJRm4Vk.jpeg) and a [link](https://boot.dev)"

        with self.assertRaises(ValueError):
            text_to_textnodes(text)

    def test_text_to_textnodes_invalid_code(self):
        text = "This is **text** with an _italic_ word and a `code block and an ![obi wan image](https://i.imgur.com/fJRm4Vk.jpeg) and a [link](https://boot.dev)"

        with self.assertRaises(ValueError):
            text_to_textnodes(text)

        def test_markdown_to_blocks(self):
            md = """
This is **bolded** paragraph

This is another paragraph with _italic_ text and `code` here
This is the same paragraph on a new line

- This is a list
- with items
            """
            blocks = markdown_to_blocks(md)
            self.assertEqual(
                blocks,
                [
                    "This is **bolded** paragraph",
                    "This is another paragraph with _italic_ text and `code` here\nThis is the same paragraph on a new line",
                    "- This is a list\n- with items",
                ],
            )

    def test_markdown_to_blocks_empty_blocks(self):
        md = """
This is **bolded** paragraph

This is another paragraph with _italic_ text and `code` here
This is the same paragraph on a new line





- This is a list
- with items
        """
        blocks = markdown_to_blocks(md)
        self.assertEqual(
            blocks,
            [
                "This is **bolded** paragraph",
                "This is another paragraph with _italic_ text and `code` here\nThis is the same paragraph on a new line",
                "- This is a list\n- with items",
            ],
        )

    def test_block_to_block_type_paragraph(self):
        text = "This is a paragraph"
        self.assertEqual(BlockType.PARAGRAPH, block_to_block_type(text))

    def test_block_to_block_type_heading(self):
        for i in range(1, 7):
            text = "#" * i + " this is some text"
            self.assertEqual(BlockType.HEADING, block_to_block_type(text))

    def test_block_to_block_type_code(self):
        text="""```
this is a code block
```"""
        self.assertEqual(BlockType.CODE, block_to_block_type(text))

    def test_block_to_block_type_quote(self):
        text = """>Quote Block"""
        self.assertEqual(BlockType.QUOTE, block_to_block_type(text))

    def test_block_toblock_type_unordered_list(self):
        text = "- First\n- Second"
        self.assertEqual(BlockType.UNORDERED_LIST, block_to_block_type(text))

    def test_block_to_block_type_ordered_list(self):
        text = "1. First\n2. Second\n3. Third"
        self.assertEqual(BlockType.ORDERED_LIST, block_to_block_type(text))
    
    def test_ordered_list_wrong_sequence(self):
        text = "1. First\n3. Third"
        self.assertEqual(BlockType.PARAGRAPH, block_to_block_type(text))

    def test_paragraphs(self):
        md = """
This is **bolded** paragraph
text in a p
tag here

This is another paragraph with _italic_ text and `code` here

"""
    
        node = markdown_to_html_node(md)
        html = node.to_html()
        self.assertEqual(
            html,
            "<div><p>This is <b>bolded</b> paragraph text in a p tag here</p><p>This is another paragraph with <i>italic</i> text and <code>code</code> here</p></div>",
        )
    
    
    def test_codeblock(self):
        md = """
```
This is text that _should_ remain
the **same** even with inline stuff
```
"""
    
        node = markdown_to_html_node(md)
        html = node.to_html()
        self.assertEqual(
            html,
            "<div><pre><code>This is text that _should_ remain\nthe **same** even with inline stuff</code></pre></div>",
        )
    def test_markdown_to_html_headings(self):
        md = """
# h1

## h2

### h3

#### h4

##### h5

###### h6
"""
        node = markdown_to_html_node(md)
        html = node.to_html()
        self.assertEqual(
            html,
            "<div><h1>h1</h1><h2>h2</h2><h3>h3</h3><h4>h4</h4><h5>h5</h5><h6>h6</h6></div>"
        )

    def test_markdown_to_html_link(self):
        md = """
This is a paragraph with a [link](https://www.google.com).
"""
        node = markdown_to_html_node(md)
        html = node.to_html()
        self.assertEqual(
            html,
            """<div><p>This is a paragraph with a <a href="https://www.google.com">link</a>.</p></div>"""
        )

    def test_markdown_to_html_image(self):
        md="""
![Description of image](url/of/image.jpg)
"""
        node = markdown_to_html_node(md)
        html = node.to_html()
        self.assertEqual(
            html,
            """<div><p><img src="url/of/image.jpg" alt="Description of image"></img></p></div>"""
        )
    def test_markdown_to_html_invalid_codeblock(self):
            md = """
```
This is text that _should_ remain
the **same** even with inline stuff

"""
            with self.assertRaises(ValueError):
                node = markdown_to_html_node(md)