# 01 — Overview

Kathiriya-Parivar-Backend. Django 4.2 LTS + DRF, project config lives in `src/sabhaya_parivar/main/` (never named `config` or `core`).

Layered flow for large domains:

```
interfaces (views / tasks / mgmt commands)
    -> application (usecases)
        -> domain (queries / operations)
            -> data (models)
```

Optional big-domain layout:

```
sabhaya_parivar/domain/$category/$subcategory/{queries.py,operations.py}
sabhaya_parivar/application/usecases/$category/$usecase_name/{__init__.py,_component.py}
```

Small apps skip this and go straight views -> services -> models.
