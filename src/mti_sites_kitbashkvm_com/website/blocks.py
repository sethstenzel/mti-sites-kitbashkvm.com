from wagtail import blocks
from wagtail.embeds.blocks import EmbedBlock
from wagtail.images.blocks import ImageBlock

TEXT_FEATURES = ["h2", "h3", "bold", "italic", "ol", "ul", "link", "document-link", "code", "hr"]


class ButtonBlock(blocks.StructBlock):
    text = blocks.CharBlock(max_length=40)
    url = blocks.CharBlock(max_length=300, help_text="A full address, or a path on this site such as /about/")


class ButtonsBlock(blocks.StructBlock):
    buttons = blocks.ListBlock(ButtonBlock(), min_num=1)

    class Meta:
        icon = "link"
        template = "website/blocks/buttons.html"


class ProductBlock(blocks.StructBlock):
    name = blocks.CharBlock(max_length=80)
    price = blocks.CharBlock(max_length=20, required=False)
    url = blocks.URLBlock()
    image = ImageBlock()


class ProductsBlock(blocks.StructBlock):
    products = blocks.ListBlock(ProductBlock(), min_num=1)

    class Meta:
        icon = "tag"
        template = "website/blocks/products.html"


class FigureBlock(blocks.StructBlock):
    image = ImageBlock()
    caption = blocks.CharBlock(required=False)

    class Meta:
        icon = "image"
        template = "website/blocks/figure.html"


class BodyBlock(blocks.StreamBlock):
    text = blocks.RichTextBlock(icon="pilcrow", features=TEXT_FEATURES, template="website/blocks/text.html")
    image = FigureBlock()
    buttons = ButtonsBlock()
    products = ProductsBlock()
    video = EmbedBlock(
        icon="media", help_text="Paste a YouTube link", max_width=1200, template="website/blocks/video.html"
    )
