
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

from config.settings import (
    ML_HISTORICAL_WINDOWS,
    validate_boolean,
)

from src.analysis.machine_learning.model_dataset import (
    get_model_feature_columns,
)


# Create a configurable preprocessing pipeline for regression models.
def create_preprocessor(
    historical_windows: tuple[int, ...] = ML_HISTORICAL_WINDOWS,
    scale_numeric: bool = False,
) -> ColumnTransformer:

    # Validate the scaling configuration.
    scale_numeric = validate_boolean(
        scale_numeric,
        "scale_numeric",
    )

    # Generate the configured model feature columns.
    feature_columns = get_model_feature_columns(
        historical_windows
    )

    # Identify categorical features.
    categorical_columns = [
        "page_type",
    ]

    # Identify historical features requiring imputation.
    imputation_columns = [
        column
        for column in feature_columns
        if column.startswith(
            ("historical_ctr_", "historical_position_")
        )
    ]

    # Identify the remaining numerical features.
    numeric_columns = [
        column
        for column in feature_columns
        if column not in categorical_columns
        and column not in imputation_columns
    ]

    # Configure numerical preprocessing.
    numeric_transformer = (
        StandardScaler()
        if scale_numeric
        else "passthrough"
    )

    # Configure historical feature imputation.
    historical_steps = [
        (
            "imputer",
            SimpleImputer(
                strategy="median",
                keep_empty_features=True,
            ),
        ),
    ]

    # Optionally scale historical numerical features.
    if scale_numeric:
        historical_steps.append(
            ("scaler", StandardScaler())
        )

    historical_transformer = Pipeline(
        steps=historical_steps
    )

    # Configure categorical feature encoding.
    categorical_transformer = OneHotEncoder(
        handle_unknown="ignore",
        sparse_output=False,
    )

    # Combine all preprocessing operations.
    preprocessor = ColumnTransformer(
        transformers=[
            (
                "numeric",
                numeric_transformer,
                numeric_columns,
            ),
            (
                "historical",
                historical_transformer,
                imputation_columns,
            ),
            (
                "categorical",
                categorical_transformer,
                categorical_columns,
            ),
        ],
        remainder="drop",
    )

    return preprocessor
