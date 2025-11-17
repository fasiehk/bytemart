from django import template
from shop.models import Product

register = template.Library()

@register.simple_tag
def total_products():
    """Return the total number of products in the database."""
    return Product.objects.count()

@register.filter
def format_price(value):
    """Format price with comma separators (e.g., 1,200.00)."""
    try:
        return "{:,.2f}".format(float(value))
    except (ValueError, TypeError):
        return value

@register.filter
def get_item(dictionary, key):
    """Get item from dictionary by key."""
    if dictionary is None:
        return None
    return dictionary.get(str(key))
