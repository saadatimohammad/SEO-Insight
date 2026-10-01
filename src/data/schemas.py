# Map stable logical column identifiers to configurable output names.
COLUMN_NAMES = {
    "date": "date",
    "country": "country",
    "device_category": "device_category",
    "landing_page": "landing_page",
    "query": "query",
    "impressions": "impressions",
    "clicks": "clicks",
    "ctr": "CTR",
    "position": "avg_position",
}

# Map normalized source column names to stable logical identifiers.
SOURCE_ALIASES = {
    "site_ctr": "ctr",
    "url_ctr": "ctr",
    "ctr": "ctr",
    "average_position": "position",
    "avg_position": "position",
    "url_clicks": "clicks",
}

# Define the metrics that require numeric validation.
NUMERIC_METRICS = ("impressions", "clicks", "ctr", "position")

# Define the required logical fields and unique keys for each dataset.
DATASET_FIELDS = {
    "site": {
        "columns": ("date", "country", "device_category", "impressions", "clicks", "ctr", "position"),
        "keys": ("date", "country", "device_category"),
    },
    "pages": {
        "columns": ("landing_page", "date", "impressions", "clicks", "ctr", "position"),
        "keys": ("landing_page", "date"),
    },
    "queries": {
        "columns": ("query", "date", "country", "device_category", "impressions", "clicks", "ctr", "position"),
        "keys": ("query", "date", "country", "device_category"),
    },
}


# Resolve a logical field to its canonical output column name.
def col(field):
    return COLUMN_NAMES[field]


# Resolve the current dataset schema without caching physical column names.
def get_dataset_schema(dataset_type):
    if dataset_type not in DATASET_FIELDS:
        raise ValueError(f"Unknown dataset type: {dataset_type}")
    fields = DATASET_FIELDS[dataset_type]
    return {
        "columns": [col(field) for field in fields["columns"]],
        "keys": [col(field) for field in fields["keys"]],
    }


# Resolve the canonical names of all numeric metrics.
def numeric_columns():
    return [col(field) for field in NUMERIC_METRICS]


# Build a source-to-output mapping from the current central column contract.
def source_column_mapping():
    mapping = {name.lower(): name for name in COLUMN_NAMES.values()}
    mapping.update({field: col(field) for field in COLUMN_NAMES})
    mapping.update({alias: col(field) for alias, field in SOURCE_ALIASES.items()})
    return mapping


# Expose dataset schemas through a mapping that resolves current names on access.
class _SchemaRegistry:

    # Resolve a dataset schema using the latest central column definitions.
    def __getitem__(self, dataset_type):
        return get_dataset_schema(dataset_type)

    # Check whether a dataset is registered.
    def __contains__(self, dataset_type):
        return dataset_type in DATASET_FIELDS

    # Iterate over supported dataset names.
    def __iter__(self):
        return iter(DATASET_FIELDS)

    # Return the number of supported datasets.
    def __len__(self):
        return len(DATASET_FIELDS)

    # Expose the registered dataset names.
    def keys(self):
        return DATASET_FIELDS.keys()

    # Expose a dataset schema or a default value.
    def get(self, dataset_type, default=None):
        return get_dataset_schema(dataset_type) if dataset_type in DATASET_FIELDS else default


DATASET_SCHEMAS = _SchemaRegistry()
