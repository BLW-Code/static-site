import unittest
from textnode import TextNode, TextType
from markdownparser import split_nodes_delimiter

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

    def test_h1(self):
        answer = [
            TextNode("This is an h1", TextType.HEADING_1)
        ]

        new_node = TextNode("#This is an h1", TextType.TEXT)
        new_nodes = split_nodes_delimiter([new_node], "#", TextType.HEADING_1)
        for i, node in enumerate(new_nodes):
            self.assertEqual(answer[i], node)

    def test_h2(self):
        answer = [
            TextNode("This is an h2", TextType.HEADING_1)
        ]

        new_node = TextNode("##This is an h2", TextType.TEXT)
        new_nodes = split_nodes_delimiter([new_node], "##", TextType.HEADING_1)
        for i, node in enumerate(new_nodes):
            self.assertEqual(answer[i], node)

    def test_h3(self):
        answer = [
            TextNode("This is an h3", TextType.HEADING_1)
        ]

        new_node = TextNode("###This is an h3", TextType.TEXT)
        new_nodes = split_nodes_delimiter([new_node], "###", TextType.HEADING_1)
        for i, node in enumerate(new_nodes):
            self.assertEqual(answer[i], node)

    def test_h4(self):
        answer = [
            TextNode("This is an h4", TextType.HEADING_1)
        ]

        new_node = TextNode("####This is an h4", TextType.TEXT)
        new_nodes = split_nodes_delimiter([new_node], "####", TextType.HEADING_1)
        for i, node in enumerate(new_nodes):
            self.assertEqual(answer[i], node)

    def test_h5(self):
        answer = [
            TextNode("This is an h5", TextType.HEADING_1)
        ]

        new_node = TextNode("#####This is an h5", TextType.TEXT)
        new_nodes = split_nodes_delimiter([new_node], "#####", TextType.HEADING_1)
        for i, node in enumerate(new_nodes):
            self.assertEqual(answer[i], node)

    def test_h6(self):
        answer = [
            TextNode("This is an h6", TextType.HEADING_1)
        ]

        new_node = TextNode("######This is an h6", TextType.TEXT)
        new_nodes = split_nodes_delimiter([new_node], "######", TextType.HEADING_1)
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
        