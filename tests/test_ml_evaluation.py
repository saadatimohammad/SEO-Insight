
import numpy as np
import pandas as pd
import pytest

from unittest.mock import Mock

from src.analysis.machine_learning.evaluation import (
    validate_evaluation_inputs,
    generate_predictions,
    calculate_metrics,
    evaluate_by_page_type,
    evaluate_model,
)

from src.analysis.machine_learning.training import (
    train_model,
)


# Create numerical evaluation data.
@pytest.fixture
def evaluation_data():

    y_true = np.array([0.10, 0.20, 0.30])
    y_pred = np.array([0.12, 0.15, 0.35])
    impressions = np.array([100, 200, 700])

    return y_true, y_pred, impressions


# Create evaluation data containing multiple page types.
@pytest.fixture
def page_type_data():

    y_true = np.array([
        0.10, 0.20, 0.05, 0.10,
        0.04, 0.08, 0.10,
    ])

    y_pred = np.array([
        0.12, 0.24, 0.06, 0.08,
        0.06, 0.04, 0.15,
    ])

    impressions = np.array([
        100, 300, 200, 800,
        50, 150, 100,
    ])

    page_types = np.array([
        "article",
        "article",
        "category",
        "category",
        "product",
        "product",
        "other",
    ])

    return y_true, y_pred, impressions, page_types


# Create a small dataset for model integration tests.
@pytest.fixture
def model_data():

    X = pd.DataFrame({
        "impressions": [100, 200, 300, 400],
        "avg_position": [2, 4, 6, 8],
        "page_type": [
            "article",
            "article",
            "product",
            "product",
        ],
        "month": [1, 1, 2, 2],
        "week_of_year": [1, 2, 5, 6],
        "day_of_week": [0, 1, 2, 3],
        "historical_impressions_4d": [
            0, 100, 200, 300
        ],
        "historical_active_days_4d": [
            0, 1, 2, 3
        ],
        "historical_ctr_4d": [
            np.nan, 0.15, 0.10, 0.08
        ],
        "historical_position_4d": [
            np.nan, 3, 5, 7
        ],
    })

    y = pd.Series(
        [0.20, 0.15, 0.10, 0.05],
        name="CTR",
    )

    metadata = X[
        ["impressions", "page_type"]
    ].copy()

    return X, y, metadata


# Verify valid numerical evaluation inputs.
def test_valid_evaluation_inputs(evaluation_data):

    validate_evaluation_inputs(*evaluation_data)


# Verify all regression metrics and diagnostic statistics.
@pytest.mark.parametrize(
    "metric, expected",
    [
        ("observations", 3),
        ("total_impressions", 1000),
        ("mae", 0.04),
        ("rmse", np.sqrt(0.0018)),
        ("r2", 0.73),
        ("weighted_mae", 0.047),
        ("weighted_rmse", np.sqrt(0.00229)),
        ("mean_actual_ctr", 0.20),
        ("mean_predicted_ctr", 0.62 / 3),
        ("weighted_actual_ctr", 0.26),
        ("weighted_predicted_ctr", 0.287),
        ("weighted_bias", 0.027),
        ("clipped_predictions_count", 0),
        ("clipped_predictions_percentage", 0),
    ],
)
def test_metric_calculations(
    evaluation_data,
    metric,
    expected,
):

    results = calculate_metrics(*evaluation_data)

    assert results[metric] == pytest.approx(expected)


# Verify perfect prediction metrics.
def test_perfect_predictions(evaluation_data):

    y_true, _, impressions = evaluation_data

    results = calculate_metrics(
        y_true,
        y_true,
        impressions,
    )

    assert results["mae"] == pytest.approx(0)
    assert results["rmse"] == pytest.approx(0)
    assert results["weighted_mae"] == pytest.approx(0)
    assert results["weighted_rmse"] == pytest.approx(0)
    assert results["weighted_bias"] == pytest.approx(0)
    assert results["r2"] == pytest.approx(1)


# Verify clipping and metrics calculated after clipping.
def test_prediction_clipping(evaluation_data):

    y_true, _, impressions = evaluation_data

    y_pred = np.array([-0.05, 0.25, 1.20])

    results = calculate_metrics(
        y_true,
        y_pred,
        impressions,
    )

    assert results["clipped_predictions_count"] == 2

    assert results[
        "clipped_predictions_percentage"
    ] == pytest.approx(200 / 3)

    assert results["mae"] == pytest.approx(0.85 / 3)

    assert results["weighted_mae"] == pytest.approx(
        0.51
    )

    assert results["weighted_predicted_ctr"] == (
        pytest.approx(0.75)
    )

    assert results["weighted_bias"] == pytest.approx(
        0.49
    )


# Verify that valid boundary predictions are not clipped.
def test_prediction_boundaries():

    results = calculate_metrics(
        np.array([0.0, 1.0]),
        np.array([0.0, 1.0]),
        np.array([100, 200]),
    )

    assert results["clipped_predictions_count"] == 0
    assert results["mae"] == pytest.approx(0)


# Verify that constant actual CTR produces undefined R-squared.
def test_constant_target_r2():

    results = calculate_metrics(
        np.array([0.10, 0.10, 0.10]),
        np.array([0.12, 0.15, 0.08]),
        np.array([100, 200, 300]),
    )

    assert np.isnan(results["r2"])


# Verify that one observation produces undefined R-squared.
def test_single_observation_r2():

    results = calculate_metrics(
        np.array([0.10]),
        np.array([0.15]),
        np.array([100]),
    )

    assert np.isnan(results["r2"])
    assert results["mae"] == pytest.approx(0.05)


# Verify that negative R-squared values are preserved.
def test_negative_r2(evaluation_data):

    y_true, _, impressions = evaluation_data

    results = calculate_metrics(
        y_true,
        np.array([0.90, 0.90, 0.90]),
        impressions,
    )

    assert results["r2"] < 0


# Verify that metric calculations do not modify input arrays.
def test_evaluation_inputs_unchanged(evaluation_data):

    y_true, _, impressions = evaluation_data

    y_pred = np.array([-0.05, 0.25, 1.20])

    original_true = y_true.copy()
    original_pred = y_pred.copy()
    original_impressions = impressions.copy()

    calculate_metrics(
        y_true,
        y_pred,
        impressions,
    )

    np.testing.assert_array_equal(
        y_true,
        original_true,
    )

    np.testing.assert_array_equal(
        y_pred,
        original_pred,
    )

    np.testing.assert_array_equal(
        impressions,
        original_impressions,
    )


# Verify support for pandas Series inputs.
def test_series_inputs(evaluation_data):

    arrays_result = calculate_metrics(*evaluation_data)

    series_result = calculate_metrics(
        *(pd.Series(values) for values in evaluation_data)
    )

    assert series_result == arrays_result


# Verify that empty evaluation inputs are rejected.
def test_empty_evaluation_inputs():

    with pytest.raises(ValueError, match="empty"):
        calculate_metrics(
            np.array([]),
            np.array([]),
            np.array([]),
        )


# Verify that inconsistent input lengths are rejected.
def test_evaluation_length_mismatch(evaluation_data):

    y_true, y_pred, impressions = evaluation_data

    with pytest.raises(ValueError, match="same length"):
        calculate_metrics(
            y_true,
            y_pred[:-1],
            impressions,
        )


# Verify that multidimensional inputs are rejected.
@pytest.mark.parametrize("input_index", [0, 1, 2])
def test_invalid_input_dimensions(
    evaluation_data,
    input_index,
):

    inputs = list(evaluation_data)

    inputs[input_index] = inputs[
        input_index
    ].reshape(-1, 1)

    with pytest.raises(
        ValueError,
        match="one-dimensional",
    ):
        calculate_metrics(*inputs)


# Verify that missing and infinite values are rejected.
@pytest.mark.parametrize("input_index", [0, 1, 2])
@pytest.mark.parametrize(
    "value",
    [np.nan, np.inf, -np.inf],
)
def test_non_finite_evaluation_values(
    evaluation_data,
    input_index,
    value,
):

    inputs = [
        values.astype(float).copy()
        for values in evaluation_data
    ]

    inputs[input_index][0] = value

    with pytest.raises(ValueError, match="finite"):
        calculate_metrics(*inputs)


# Verify that invalid actual CTR values are rejected.
@pytest.mark.parametrize("value", [-0.01, 1.01])
def test_invalid_actual_ctr(
    evaluation_data,
    value,
):

    y_true, y_pred, impressions = evaluation_data

    y_true[0] = value

    with pytest.raises(
        ValueError,
        match="between 0 and 1",
    ):
        calculate_metrics(
            y_true,
            y_pred,
            impressions,
        )


# Verify that non-positive impressions are rejected.
@pytest.mark.parametrize("value", [0, -100])
def test_invalid_impressions(
    evaluation_data,
    value,
):

    y_true, y_pred, impressions = evaluation_data

    impressions[0] = value

    with pytest.raises(ValueError, match="positive"):
        calculate_metrics(
            y_true,
            y_pred,
            impressions,
        )


# Verify page type grouping and observation counts.
def test_page_type_groups(page_type_data):

    results = evaluate_by_page_type(*page_type_data)

    assert results["page_type"].tolist() == [
        "article",
        "category",
        "other",
        "product",
    ]

    assert results["observations"].tolist() == [
        2, 2, 1, 2
    ]

    assert results["total_impressions"].tolist() == [
        400, 1000, 100, 200
    ]


# Verify metrics for each page type.
@pytest.mark.parametrize(
    "page_type, mae, weighted_mae, bias",
    [
        ("article", 0.030, 0.035, 0.035),
        ("category", 0.015, 0.018, -0.014),
        ("other", 0.050, 0.050, 0.050),
        ("product", 0.030, 0.035, -0.025),
    ],
)
def test_page_type_metrics(
    page_type_data,
    page_type,
    mae,
    weighted_mae,
    bias,
):

    results = evaluate_by_page_type(
        *page_type_data
    ).set_index("page_type")

    row = results.loc[page_type]

    assert row["mae"] == pytest.approx(mae)

    assert row["weighted_mae"] == pytest.approx(
        weighted_mae
    )

    assert row["weighted_bias"] == pytest.approx(
        bias
    )


# Verify undefined R-squared for a single page type observation.
def test_page_type_single_observation(page_type_data):

    results = evaluate_by_page_type(
        *page_type_data
    ).set_index("page_type")

    assert np.isnan(
        results.loc["other", "r2"]
    )


# Verify that grouped totals match overall totals.
def test_page_type_totals(page_type_data):

    y_true, y_pred, impressions, page_types = (
        page_type_data
    )

    overall = calculate_metrics(
        y_true,
        y_pred,
        impressions,
    )

    grouped = evaluate_by_page_type(
        y_true,
        y_pred,
        impressions,
        page_types,
    )

    assert grouped["observations"].sum() == (
        overall["observations"]
    )

    assert grouped["total_impressions"].sum() == (
        overall["total_impressions"]
    )

    combined_weighted_mae = np.average(
        grouped["weighted_mae"],
        weights=grouped["total_impressions"],
    )

    assert combined_weighted_mae == pytest.approx(
        overall["weighted_mae"]
    )


# Verify that invalid page type lengths are rejected.
def test_page_type_length_mismatch(page_type_data):

    y_true, y_pred, impressions, page_types = (
        page_type_data
    )

    with pytest.raises(
        ValueError,
        match="match evaluation observations",
    ):
        evaluate_by_page_type(
            y_true,
            y_pred,
            impressions,
            page_types[:-1],
        )


# Verify that multidimensional page types are rejected.
def test_page_type_dimensions(page_type_data):

    y_true, y_pred, impressions, page_types = (
        page_type_data
    )

    with pytest.raises(
        ValueError,
        match="match evaluation observations",
    ):
        evaluate_by_page_type(
            y_true,
            y_pred,
            impressions,
            page_types.reshape(-1, 1),
        )


# Verify that invalid page type values are rejected.
@pytest.mark.parametrize(
    "value",
    [None, np.nan, "", "   ", 123],
)
def test_invalid_page_type_values(
    page_type_data,
    value,
):

    y_true, y_pred, impressions, page_types = (
        page_type_data
    )

    page_types = page_types.astype(object)
    page_types[0] = value

    with pytest.raises(
        ValueError,
        match="non-empty strings",
    ):
        evaluate_by_page_type(
            y_true,
            y_pred,
            impressions,
            page_types,
        )


# Verify that raw predictions are returned without clipping.
def test_generate_raw_predictions(model_data):

    X, _, _ = model_data

    model = Mock()

    model.predict.return_value = np.array([
        -0.10, 0.20, 0.30, 1.20
    ])

    predictions = generate_predictions(model, X)

    np.testing.assert_array_equal(
        predictions,
        model.predict.return_value,
    )

    model.predict.assert_called_once_with(X)


# Verify that invalid feature input types are rejected.
@pytest.mark.parametrize("value", [[], {}, None])
def test_invalid_prediction_input_type(value):

    with pytest.raises(ValueError, match="DataFrame"):
        generate_predictions(Mock(), value)


# Verify that empty prediction data is rejected.
def test_empty_prediction_data(model_data):

    X, _, _ = model_data

    with pytest.raises(ValueError, match="empty"):
        generate_predictions(
            Mock(),
            X.iloc[:0],
        )


# Verify that multidimensional predictions are rejected.
def test_invalid_prediction_dimensions(model_data):

    X, _, _ = model_data

    model = Mock()
    model.predict.return_value = np.zeros((len(X), 1))

    with pytest.raises(
        ValueError,
        match="one-dimensional",
    ):
        generate_predictions(model, X)


# Verify that inconsistent prediction counts are rejected.
def test_prediction_count_mismatch(model_data):

    X, _, _ = model_data

    model = Mock()
    model.predict.return_value = np.zeros(len(X) - 1)

    with pytest.raises(ValueError, match="count"):
        generate_predictions(model, X)


# Verify that non-finite model predictions are rejected.
@pytest.mark.parametrize(
    "value",
    [np.nan, np.inf, -np.inf],
)
def test_non_finite_predictions(
    model_data,
    value,
):

    X, _, _ = model_data

    model = Mock()

    model.predict.return_value = np.array([
        value, 0.20, 0.30, 0.40
    ])

    with pytest.raises(ValueError, match="finite"):
        generate_predictions(model, X)


# Verify evaluation of a trained regression pipeline.
def test_evaluate_trained_model(model_data):

    X, y, metadata = model_data

    model, _ = train_model(
        "linear_regression",
        X,
        y,
        historical_windows=(4,),
    )

    overall, grouped = evaluate_model(
        model,
        X,
        y,
        metadata,
    )

    assert isinstance(overall, dict)
    assert isinstance(grouped, pd.DataFrame)

    assert overall["observations"] == len(X)

    assert overall["total_impressions"] == (
        metadata["impressions"].sum()
    )

    assert np.isfinite(overall["weighted_mae"])

    assert grouped["page_type"].tolist() == [
        "article",
        "product",
    ]


# Verify that evaluation generates predictions only once.
def test_evaluation_predicts_once(model_data):

    X, y, metadata = model_data

    model = Mock()
    model.predict.return_value = y.to_numpy()

    overall, grouped = evaluate_model(
        model,
        X,
        y,
        metadata,
    )

    model.predict.assert_called_once_with(X)
    model.fit.assert_not_called()

    assert overall["mae"] == pytest.approx(0)
    assert grouped["mae"].eq(0).all()


# Verify that invalid evaluation input types are rejected.
@pytest.mark.parametrize(
    "input_index, message",
    [
        (0, "DataFrame"),
        (1, "Series"),
        (2, "DataFrame"),
    ],
)
def test_invalid_model_evaluation_types(
    model_data,
    input_index,
    message,
):

    inputs = list(model_data)
    inputs[input_index] = None

    with pytest.raises(ValueError, match=message):
        evaluate_model(Mock(), *inputs)


# Verify that inconsistent evaluation lengths are rejected.
def test_model_evaluation_length_mismatch(model_data):

    X, y, metadata = model_data

    with pytest.raises(ValueError, match="same length"):
        evaluate_model(
            Mock(),
            X,
            y.iloc[:-1],
            metadata,
        )


# Verify that inconsistent evaluation indices are rejected.
@pytest.mark.parametrize("input_index", [1, 2])
def test_model_evaluation_index_mismatch(
    model_data,
    input_index,
):

    inputs = list(model_data)

    inputs[input_index].index = (
        inputs[input_index].index + 1
    )

    with pytest.raises(ValueError, match="indices"):
        evaluate_model(Mock(), *inputs)


# Verify that missing metadata columns are rejected.
@pytest.mark.parametrize(
    "column",
    ["impressions", "page_type"],
)
def test_missing_metadata_columns(
    model_data,
    column,
):

    X, y, metadata = model_data

    metadata = metadata.drop(columns=[column])

    with pytest.raises(
        ValueError,
        match="Missing required columns",
    ):
        evaluate_model(
            Mock(),
            X,
            y,
            metadata,
        )


# Verify that evaluation does not modify input data.
def test_model_evaluation_inputs_unchanged(model_data):

    X, y, metadata = model_data

    original_X = X.copy(deep=True)
    original_y = y.copy(deep=True)
    original_metadata = metadata.copy(deep=True)

    model = Mock()

    model.predict.return_value = np.array([
        -0.10, 0.20, 0.30, 1.20
    ])

    evaluate_model(
        model,
        X,
        y,
        metadata,
    )

    pd.testing.assert_frame_equal(
        X,
        original_X,
    )

    pd.testing.assert_series_equal(
        y,
        original_y,
    )

    pd.testing.assert_frame_equal(
        metadata,
        original_metadata,
    )
