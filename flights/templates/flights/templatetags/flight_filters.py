from django import template

register = template.Library()


@register.filter
def duration_display(minutes):
    """
    Convert duration in minutes to a human-readable format.

    Args:
        minutes: Integer representing duration in minutes

    Returns:
        String in format "Xh Ym" or just "Ym" if less than an hour

    Example:
        360 -> "6h 0m"
        195 -> "3h 15m"
        45 -> "45m"
    """
    if not minutes:
        return "0m"

    hours = minutes // 60
    mins = minutes % 60

    if hours > 0:
        return f"{hours}h {mins}m"
    else:
        return f"{mins}m"
