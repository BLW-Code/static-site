import unittest
from generate_page import extract_title


class TestGeneratePage(unittest.TestCase):
    def test_extract_title_valid_md(self):
        md= """
    # Tolkien Fan Club
    
    ![JRR Tolkien sitting](/images/tolkien.png)
    
    Here's the deal, **I like Tolkien**.
    
    > "I am in fact a Hobbit in all but size."
    >
    > -- J.R.R. Tolkien
    
    ## Blog posts
    
    - [Why Glorfindel is More Impressive than Legolas](/blog/glorfindel)
    - [Why Tom Bombadil Was a Mistake](/blog/tom)
    - [The Unparalleled Majesty of "The Lord of the Rings"](/blog/majesty)
    
    ## Reasons I like Tolkien
    """
        title = extract_title(md)
        self.assertEqual(title, "Tolkien Fan Club")

    def test_extract_title_invalid_md(self):
        md= """
    Tolkien Fan Club
    
    ![JRR Tolkien sitting](/images/tolkien.png)
    
    Here's the deal, **I like Tolkien**.
    
    > "I am in fact a Hobbit in all but size."
    >
    > -- J.R.R. Tolkien
    
    ## Blog posts
    
    - [Why Glorfindel is More Impressive than Legolas](/blog/glorfindel)
    - [Why Tom Bombadil Was a Mistake](/blog/tom)
    - [The Unparalleled Majesty of "The Lord of the Rings"](/blog/majesty)
    
    ## Reasons I like Tolkien
    """
        with self.assertRaises(ValueError):
            title = extract_title(md)