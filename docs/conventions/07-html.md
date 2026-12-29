# HTML and Django templates

- Date: 2025-11-26
- Author(s): [Mukhammad Karimov](@heykarimoff), [Ibrohim Ermatov](@Ibrohimbek)
- Status: `Active`

## Table of Contents

- [Prefer object properties to hard-coded comparisons](#prefer-object-properties-to-hard-coded-comparisons)

## Prefer object properties to hard-coded comparisons

Instead of:

```html
{% if obj.channel == "FIELD_SALES" %}
    ...
{% endif %}
```

add a property to the model/class to allow:

```html
{% if obj.is_field_sales %}
    ...
{% endif %}
```
