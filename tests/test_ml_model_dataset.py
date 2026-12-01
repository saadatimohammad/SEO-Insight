
import pandas as pd
import pytest

from config.settings import (
    ML_DEFAULT_MIN_IMPRESSIONS,
    ML_MIN_IMPRESSIONS_BY_PAGE_TYPE,
    ML_HISTORICAL_WINDOWS,
)

from src.analysis.machine_learning.model_dataset import (
    filter_eligible_observations,
    get_model_feature_columns,
    prepare_model_dataset,
)


# ============================================================
# 1. IMPRESSION FILTERING TESTS
# ============================================================

# Create sample observations with different page types.
@pytest.fixture
def sample_data():

    return pd.DataFrame({
        "landing_page": [
            "/article-a/",
            "/article-b/",
            "/category-a/",
            "/category-b/",
            "/product-a/",
            "/product-b/",
            "/other-a/",
            "/unknown-a/",
        ],
        "page_type": [
            "article",
            "article",
            "category",
            "category",
            "product",
            "product",
            "other",
            "unknown",
        ],
        "impressions": [
            100, 19, 50, 4, 10, 1, 5, 3
        ],
    })


# Verify that page-type-specific thresholds are applied.
def test_page_type_thresholds(sample_data):

    result = filter_eligible_observations(
        sample_data,
        default_min_impressions=5,
        min_impressions_by_page_type={
            "article": 20,
            "category": 5,
            "product": 1,
            "other": 5,
        },
    )

    assert result["landing_page"].tolist() == [
        "/article-a/",
        "/category-a/",
        "/product-a/",
        "/product-b/",
        "/other-a/",
    ]


# Verify that observations equal to the threshold are retained.
def test_threshold_boundary():

    data = pd.DataFrame({
        "page_type": ["product"] * 3,
        "impressions": [9, 10, 11],
    })

    result = filter_eligible_observations(
        data,
        default_min_impressions=10,
        min_impressions_by_page_type={},
    )

    assert result["impressions"].tolist() == [10, 11]


# Verify that unknown page types use the default threshold.
def test_unknown_page_type():

    data = pd.DataFrame({
        "page_type": ["unknown", "unknown"],
        "impressions": [4, 5],
    })

    result = filter_eligible_observations(
        data,
        default_min_impressions=5,
        min_impressions_by_page_type={
            "article": 20,
        },
    )

    assert result["impressions"].tolist() == [5]


# Verify that an empty threshold dictionary uses the default.
def test_empty_threshold_dictionary(sample_data):

    result = filter_eligible_observations(
        sample_data,
        default_min_impressions=1,
        min_impressions_by_page_type={},
    )

    assert len(result) == len(sample_data)


# Verify that configured thresholds are used by default.
def test_configured_thresholds(sample_data):

    result = filter_eligible_observations(sample_data)

    expected_pages = [
        row.landing_page
        for row in sample_data.itertuples(index=False)
        if row.impressions >= ML_MIN_IMPRESSIONS_BY_PAGE_TYPE.get(
            row.page_type,
            ML_DEFAULT_MIN_IMPRESSIONS,
        )
    ]

    assert result["landing_page"].tolist() == expected_pages


# Verify that zero-impression observations are excluded.
def test_zero_impressions():

    data = pd.DataFrame({
        "page_type": ["product", "product"],
        "impressions": [0, 1],
    })

    result = filter_eligible_observations(
        data,
        default_min_impressions=1,
        min_impressions_by_page_type={},
    )

    assert result["impressions"].tolist() == [1]


# Verify that filtering does not modify the original dataframe.
def test_original_dataframe_unchanged(sample_data):

    original = sample_data.copy(deep=True)

    filter_eligible_observations(sample_data)

    pd.testing.assert_frame_equal(
        sample_data,
        original,
    )


# Verify that the filtered dataframe is independent.
def test_independent_dataframe(sample_data):

    original = sample_data.copy(deep=True)

    result = filter_eligible_observations(
        sample_data,
        default_min_impressions=1,
        min_impressions_by_page_type={},
    )

    result.loc[0, "impressions"] = 999

    pd.testing.assert_frame_equal(
        sample_data,
        original,
    )


# Verify that the output index is reset.
def test_reset_index(sample_data):

    result = filter_eligible_observations(sample_data)

    assert result.index.tolist() == list(
        range(len(result))
    )


# Verify that required columns are validated.
@pytest.mark.parametrize(
    "column",
    ["page_type", "impressions"],
)
def test_missing_required_columns(sample_data, column):

    data = sample_data.drop(columns=[column])

    with pytest.raises(ValueError, match="Missing required columns"):
        filter_eligible_observations(data)


# Verify that invalid impression values are rejected.
@pytest.mark.parametrize(
    "value",
    [
        -1,
        float("nan"),
        float("inf"),
        float("-inf"),
        "invalid",
    ],
)
def test_invalid_impressions(value):

    data = pd.DataFrame({
        "page_type": ["product"],
        "impressions": [value],
    })

    with pytest.raises(ValueError):
        filter_eligible_observations(data)


# Verify that invalid default thresholds are rejected.
@pytest.mark.parametrize(
    "threshold",
    [0, -1, 1.5, True, "10"],
)
def test_invalid_default_threshold(sample_data, threshold):

    with pytest.raises(ValueError):
        filter_eligible_observations(
            sample_data,
            default_min_impressions=threshold,
        )


# Verify that invalid page-type thresholds are rejected.
@pytest.mark.parametrize(
    "thresholds",
    [
        {"product": 0},
        {"product": -1},
        {"product": 1.5},
        {"product": True},
        {"": 10},
        {1: 10},
        [],
    ],
)
def test_invalid_page_type_thresholds(
    sample_data,
    thresholds,
):

    with pytest.raises(ValueError):
        filter_eligible_observations(
            sample_data,
            min_impressions_by_page_type=thresholds,
        )


# Verify that empty input is handled correctly.
def test_empty_dataframe(sample_data):

    data = sample_data.iloc[0:0].copy()

    result = filter_eligible_observations(data)

    assert result.empty
    assert result.columns.tolist() == data.columns.tolist()


# Verify that all observations can be excluded.
def test_all_observations_excluded(sample_data):

    result = filter_eligible_observations(
        sample_data,
        default_min_impressions=1000,
        min_impressions_by_page_type={},
    )

    assert result.empty


# ============================================================
# 2. MODEL FEATURE COLUMN TESTS
# ============================================================

# Verify that configured historical windows are supported.
def test_default_feature_columns():

    columns = get_model_feature_columns()

    assert len(columns) == 6 + 4 * len(ML_HISTORICAL_WINDOWS)
    assert len(columns) == len(set(columns))


# Verify the exact feature names and ordering.
def test_custom_feature_columns():

    columns = get_model_feature_columns((4, 12))

    assert columns == [
        "impressions",
        "avg_position",
        "page_type",
        "month",
        "week_of_year",
        "day_of_week",
        "historical_impressions_4d",
        "historical_active_days_4d",
        "historical_ctr_4d",
        "historical_position_4d",
        "historical_impressions_12d",
        "historical_active_days_12d",
        "historical_ctr_12d",
        "historical_position_12d",
    ]


# Verify that forbidden columns are excluded from model features.
def test_forbidden_feature_columns():

    columns = get_model_feature_columns((4, 12))

    forbidden_columns = {
        "CTR",
        "clicks",
        "landing_page",
        "date",
    }

    assert not forbidden_columns.intersection(columns)


# Verify that invalid historical windows are rejected.
@pytest.mark.parametrize(
    "windows",
    [
        (),
        (0,),
        (-4,),
        (4, 4),
        (True,),
    ],
)
def test_invalid_historical_windows(windows):

    with pytest.raises(ValueError):
        get_model_feature_columns(windows)


# ============================================================
# 3. MODEL DATASET PREPARATION TESTS
# ============================================================

# Create model-ready observations with historical features.
@pytest.fixture
def model_data():

    return pd.DataFrame({
        "landing_page": ["/page-a/", "/page-b/"],
        "date": pd.to_datetime([
            "2025-01-06",
            "2025-01-13",
        ]),
        "impressions": [100, 200],
        "clicks": [10, 40],
        "CTR": [0.10, 0.20],
        "avg_position": [5.0, 3.0],
        "page_type": ["article", "product"],
        "month": [1, 1],
        "week_of_year": [2, 3],
        "day_of_week": [0, 0],
        "historical_impressions_4d": [0.0, 500.0],
        "historical_active_days_4d": [0, 3],
        "historical_ctr_4d": [float("nan"), 0.15],
        "historical_position_4d": [float("nan"), 4.0],
    }, index=[10, 20])


# Verify the dimensions of all model dataset outputs.
def test_model_dataset_shapes(model_data):

    X, y, weights, metadata = prepare_model_dataset(
        model_data,
        historical_windows=(4,),
        use_impression_weights=True,
    )

    assert X.shape == (2, 10)
    assert y.shape == (2,)
    assert weights.shape == (2,)
    assert metadata.shape == (2, 7)


# Verify that only explicitly allowed features enter the model.
def test_model_feature_selection(model_data):

    data = model_data.copy()
    data["unexpected_column"] = 999

    X, _, _, _ = prepare_model_dataset(
        data,
        historical_windows=(4,),
    )

    assert X.columns.tolist() == get_model_feature_columns((4,))
    assert "unexpected_column" not in X.columns


# Verify that the observed CTR is used as the target.
def test_model_target(model_data):

    _, y, _, _ = prepare_model_dataset(
        model_data,
        historical_windows=(4,),
    )

    assert y.tolist() == [0.10, 0.20]
    assert y.name == "CTR"


# Verify that impression-based weights are generated correctly.
def test_impression_weights(model_data):

    X, _, weights, _ = prepare_model_dataset(
        model_data,
        historical_windows=(4,),
        use_impression_weights=True,
    )

    assert weights.tolist() == [100.0, 200.0]
    assert weights.name == "sample_weight"
    assert weights.eq(X["impressions"]).all()


# Verify that sample weighting can be disabled.
def test_disabled_sample_weights(model_data):

    _, _, weights, _ = prepare_model_dataset(
        model_data,
        historical_windows=(4,),
        use_impression_weights=False,
    )

    assert weights is None


# Verify that metadata contains the expected reporting columns.
def test_model_metadata(model_data):

    _, _, _, metadata = prepare_model_dataset(
        model_data,
        historical_windows=(4,),
    )

    assert metadata.columns.tolist() == [
        "landing_page",
        "date",
        "page_type",
        "impressions",
        "clicks",
        "CTR",
        "avg_position",
    ]

    pd.testing.assert_frame_equal(
        metadata,
        model_data[metadata.columns].reset_index(drop=True),
    )


# Verify that all output indices remain aligned.
def test_model_dataset_index_alignment(model_data):

    X, y, weights, metadata = prepare_model_dataset(
        model_data,
        historical_windows=(4,),
        use_impression_weights=True,
    )

    assert X.index.equals(y.index)
    assert X.index.equals(weights.index)
    assert X.index.equals(metadata.index)
    assert X.index.tolist() == [0, 1]


# Verify that expected historical missing values are preserved.
def test_historical_missing_values_preserved(model_data):

    X, _, _, _ = prepare_model_dataset(
        model_data,
        historical_windows=(4,),
    )

    assert pd.isna(X.loc[0, "historical_ctr_4d"])
    assert pd.isna(X.loc[0, "historical_position_4d"])

    assert X.loc[0, "historical_impressions_4d"] == 0
    assert X.loc[0, "historical_active_days_4d"] == 0

    assert X.loc[1, "historical_ctr_4d"] == 0.15
    assert X.loc[1, "historical_position_4d"] == 4.0


# Verify that model preparation does not modify the input.
def test_model_input_unchanged(model_data):

    original = model_data.copy(deep=True)

    prepare_model_dataset(
        model_data,
        historical_windows=(4,),
    )

    pd.testing.assert_frame_equal(
        model_data,
        original,
    )


# Verify that empty model datasets are rejected.
def test_empty_model_dataset(model_data):

    data = model_data.iloc[0:0].copy()

    with pytest.raises(ValueError, match="empty model dataset"):
        prepare_model_dataset(
            data,
            historical_windows=(4,),
        )


# Verify that missing model columns are rejected.
def test_missing_model_columns(model_data):

    data = model_data.drop(
        columns=["historical_ctr_4d"]
    )

    with pytest.raises(ValueError, match="Missing required columns"):
        prepare_model_dataset(
            data,
            historical_windows=(4,),
        )


# Verify that invalid CTR targets are rejected.
@pytest.mark.parametrize(
    "value",
    [
        -0.01,
        1.01,
        float("nan"),
        float("inf"),
    ],
)
def test_invalid_model_target(model_data, value):

    data = model_data.copy()
    data.loc[10, "CTR"] = value

    with pytest.raises(ValueError, match="CTR"):
        prepare_model_dataset(
            data,
            historical_windows=(4,),
        )


# Verify that zero-impression model observations are rejected.
def test_invalid_model_impressions(model_data):

    data = model_data.copy()
    data.loc[10, "impressions"] = 0

    with pytest.raises(ValueError, match="positive impressions"):
        prepare_model_dataset(
            data,
            historical_windows=(4,),
        )


# Verify that invalid sample weighting settings are rejected.
def test_invalid_sample_weight_setting(model_data):

    with pytest.raises(ValueError, match="boolean"):
        prepare_model_dataset(
            model_data,
            historical_windows=(4,),
            use_impression_weights="true",
        )
