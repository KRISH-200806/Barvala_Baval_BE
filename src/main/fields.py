from django.db import models


class AmountField(models.DecimalField):
    """Fixed-precision field for monetary values. Never use FloatField for money."""

    def __init__(self, *args, **kwargs):
        kwargs.setdefault("max_digits", 14)
        kwargs.setdefault("decimal_places", 2)
        super().__init__(*args, **kwargs)
