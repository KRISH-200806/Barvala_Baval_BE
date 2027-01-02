from django.db import models


class SubCategory(models.Model):
    main_category = models.ForeignKey(
        "business.MainCategory", related_name="subcategories", on_delete=models.CASCADE
    )
    name = models.CharField(max_length=255)

    class Meta:
        indexes = [
            models.Index(fields=["main_category", "name"], name="subcat_main_name_idx"),
        ]

    def __str__(self):
        return self.name
