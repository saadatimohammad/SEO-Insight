
import numpy as np
import pandas as pd
import pytest

from sklearn.compose import ColumnTransformer

from src.analysis.machine_learning.preprocessing import (
    create_preprocessor,
)


# Create sample training features with historical missing values.
@pytest.fixture
def training_data():

    return pd.DataFrame({
        "impressions": [100, 200, 300],
        "avg_position": [3.0, 5.0, 7.0],
        "page_type": ["article", "product", "category"],
        "month": [1, 2, 3],
        "week_of_year": [2, 6, 10],
        "day_of_week": [0, 2, 4],
        "historical_impressions_4d": [0.0, 400.0, 800.0],
        "historical_active_days_4d": [0, 2, 4],
        "historical_ctr_4d": [np.nan, 0.10, 0.20],
        "historical_position_4d": [np.nan, 4.0, 6.0],
    })


# Verify that a ColumnTransformer is returned.
def test_preprocessor_type():

    preprocessor = create_preprocessor(
        historical_windows=(4,),
    )

    assert isinstance(preprocessor, ColumnTransformer)


# Verify the transformed dataset dimensions.
def test_transformed_shape(training_data):

    preprocessor = create_preprocessor(
        historical_windows=(4,),
    )

    result = preprocessor.fit_transform(training_data)

    assert result.shape == (3, 12)


# Verify that missing values are removed.
def test_missing_values_removed(training_data):

    preprocessor = create_preprocessor(
        historical_windows=(4,),
    )

    result = preprocessor.fit_transform(training_data)

    assert not np.isnan(result).any()
    assert np.isfinite(result).all()


# Verify that historical medians are calculated correctly.
def test_median_imputation(training_data):

    preprocessor = create_preprocessor(
        historical_windows=(4,),
    )

    result = preprocessor.fit_transform(training_data)

    columns = preprocessor.get_feature_names_out()

    ctr_index = list(columns).index(
        "historical__historical_ctr_4d"
    )

    position_index = list(columns).index(
        "historical__historical_position_4d"
    )

    assert result[0, ctr_index] == pytest.approx(0.15)
    assert result[0, position_index] == pytest.approx(5.0)


# Verify that numerical values remain unchanged without scaling.
def test_numeric_passthrough(training_data):

    preprocessor = create_preprocessor(
        historical_windows=(4,),
        scale_numeric=False,
    )

    result = preprocessor.fit_transform(training_data)

    columns = preprocessor.get_feature_names_out()

    index = list(columns).index(
        "numeric__impressions"
    )

    np.testing.assert_array_equal(
        result[:, index],
        training_data["impressions"].to_numpy(),
    )


# Verify that optional numerical scaling works correctly.
def test_numeric_scaling(training_data):

    preprocessor = create_preprocessor(
        historical_windows=(4,),
        scale_numeric=True,
    )

    result = preprocessor.fit_transform(training_data)

    columns = preprocessor.get_feature_names_out()

    numeric_indices = [
        index
        for index, column in enumerate(columns)
        if column.startswith(
            ("numeric__", "historical__")
        )
    ]

    np.testing.assert_allclose(
        result[:, numeric_indices].mean(axis=0),
        0,
        atol=1e-10,
    )

    np.testing.assert_allclose(
        result[:, numeric_indices].std(axis=0),
        1,
        atol=1e-10,
    )


# Verify that categorical features are one-hot encoded.
def test_categorical_encoding(training_data):

    preprocessor = create_preprocessor(
        historical_windows=(4,),
    )

    result = preprocessor.fit_transform(training_data)

    columns = preprocessor.get_feature_names_out()

    categorical_indices = [
        index
        for index, column in enumerate(columns)
        if column.startswith("categorical__")
    ]

    encoded = result[:, categorical_indices]

    assert encoded.shape == (3, 3)

    np.testing.assert_array_equal(
        encoded.sum(axis=1),
        np.ones(3),
    )

    assert np.isin(encoded, [0, 1]).all()


# Verify that unseen page types are handled without errors.
def test_unknown_page_type(training_data):

    preprocessor = create_preprocessor(
        historical_windows=(4,),
    )

    preprocessor.fit(training_data)

    validation_data = training_data.iloc[[0]].copy()

    validation_data["page_type"] = "unknown"

    result = preprocessor.transform(validation_data)

    columns = preprocessor.get_feature_names_out()

    categorical_indices = [
        index
        for index, column in enumerate(columns)
        if column.startswith("categorical__")
    ]

    assert result.shape == (1, 12)
    assert np.isfinite(result).all()

    np.testing.assert_array_equal(
        result[:, categorical_indices],
        np.zeros((1, 3)),
    )


# Verify that completely missing historical columns are retained.
def test_empty_historical_column(training_data):

    data = training_data.copy()

    data["historical_ctr_4d"] = np.nan

    preprocessor = create_preprocessor(
        historical_windows=(4,),
    )

    result = preprocessor.fit_transform(data)

    columns = preprocessor.get_feature_names_out()

    index = list(columns).index(
        "historical__historical_ctr_4d"
    )

    assert result.shape == (3, 12)

    np.testing.assert_array_equal(
        result[:, index],
        np.zeros(3),
    )


# Verify that validation data uses training imputation statistics.
def test_training_only_imputation(training_data):

    preprocessor = create_preprocessor(
        historical_windows=(4,),
    )

    preprocessor.fit(training_data)

    imputer = (
        preprocessor
        .named_transformers_["historical"]
        .named_steps["imputer"]
    )

    original_statistics = imputer.statistics_.copy()

    validation_data = training_data.copy()

    validation_data["historical_ctr_4d"] = [
        np.nan, 0.80, 0.90
    ]

    result = preprocessor.transform(validation_data)

    columns = preprocessor.get_feature_names_out()

    index = list(columns).index(
        "historical__historical_ctr_4d"
    )

    assert result[0, index] == pytest.approx(0.15)

    np.testing.assert_array_equal(
        original_statistics,
        imputer.statistics_,
    )


# Verify that unexpected columns are excluded.
def test_unexpected_columns_excluded(training_data):

    data = training_data.copy()

    data["unexpected_column"] = 999

    preprocessor = create_preprocessor(
        historical_windows=(4,),
    )

    result = preprocessor.fit_transform(data)

    assert result.shape == (3, 12)

    assert not any(
        "unexpected_column" in column
        for column in preprocessor.get_feature_names_out()
    )


# Verify that preprocessing does not modify the input dataframe.
def test_original_dataframe_unchanged(training_data):

    original = training_data.copy(deep=True)

    preprocessor = create_preprocessor(
        historical_windows=(4,),
        scale_numeric=True,
    )

    preprocessor.fit_transform(training_data)

    pd.testing.assert_frame_equal(
        training_data,
        original,
    )


# Verify that missing required features are rejected.
def test_missing_required_feature(training_data):

    data = training_data.drop(
        columns=["historical_ctr_4d"]
    )

    preprocessor = create_preprocessor(
        historical_windows=(4,),
    )

    with pytest.raises(ValueError):
        preprocessor.fit_transform(data)


# Verify that invalid scaling configurations are rejected.
@pytest.mark.parametrize(
    "value",
    [1, 0, "true", None],
)
def test_invalid_scaling_configuration(value):

    with pytest.raises(ValueError):
        create_preprocessor(
            historical_windows=(4,),
            scale_numeric=value,
        )


# Verify that invalid historical windows are rejected.
@pytest.mark.parametrize(
    "windows",
    [(), (0,), (-4,), (4, 4), (True,)],
)
def test_invalid_historical_windows(windows):

    with pytest.raises(ValueError):
        create_preprocessor(
            historical_windows=windows,
        )
