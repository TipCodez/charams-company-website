from django import template

register = template.Library()

ILLUSTRATIONS = {
    "timber": "timber", "electrical": "electrical", "cold-store": "cold-store", "plumbing": "plumbing",
}


@register.filter
def store_picture(store, banner=False):
    from django.templatetags.static import static

    image = (store.banner_image or store.image) if banner else store.image
    if image:
        return image.url
    picture = ILLUSTRATIONS.get(store.slug, "placeholder")
    return static(f"images/{picture}.webp")
