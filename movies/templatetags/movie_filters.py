from django import template

register = template.Library()


@register.filter
def star_range(value):
    try:
        return range(int(value))
    except (ValueError, TypeError):
        return range(0)


@register.filter
def empty_star_range(value, max_stars=5):
    try:
        filled = int(value)
        return range(max(0, int(max_stars) - filled))
    except (ValueError, TypeError):
        return range(int(max_stars))


@register.filter
def to_int(value):
    try:
        return int(value)
    except (ValueError, TypeError):
        return 0


@register.filter
def subtract(value, arg):
    try:
        return int(value) - int(arg)
    except (ValueError, TypeError):
        return 0


@register.filter
def rating_percentage(value, max_val=10):
    try:
        return (float(value) / float(max_val)) * 100
    except (ValueError, TypeError, ZeroDivisionError):
        return 0
