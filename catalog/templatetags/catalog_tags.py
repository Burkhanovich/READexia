from django import template

register = template.Library()


@register.filter
def format_uzs(value):
    """Format a number as UZS currency: 150000 -> 150 000 UZS"""
    if value is None:
        return "N/A"
    try:
        num = int(value)
        formatted = f"{num:,}".replace(",", " ")
        return f"{formatted} UZS"
    except (ValueError, TypeError):
        return str(value)
