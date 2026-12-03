# test_qtcharts_helpers.py

from efiAnyQt import ( QChart, QLineSeries, QValueAxis, makeLineSeries, makeValueAxis, makeChart,)

# -------------------------------------------------
# Test disponibilité QtCharts
# -------------------------------------------------

def test_qtcharts_availability():
    """
    QtCharts est optionnel.
    Si QChart est absent, les autres symboles doivent l'être aussi.
    """
    if QChart is None:
        assert QLineSeries is None
        assert QValueAxis is None
    else:
        assert QLineSeries is not None
        assert QValueAxis is not None


# -------------------------------------------------
# Test helpers QtCharts
# -------------------------------------------------

def test_qtcharts_helpers():
    """
    Test fonctionnel minimal des helpers QtCharts,
    sans affichage graphique et sans boucle Qt.
    """
    if QChart is None:
        # QtCharts non disponible : test neutre
        return

    # --- QLineSeries helper ---
    series = makeLineSeries(
        name="test",
        points=[(0, 0), (1, 1), (2, 4)],
    )

    assert series is not None
    assert isinstance(series, QLineSeries)
    assert series.name() == "test"
    assert series.count() == 3

    # --- QValueAxis helper ---
    axis_x = makeValueAxis(
        title="X",
        minimum=0,
        maximum=2,
        tickCount=3,
    )

    axis_y = makeValueAxis(
        title="Y",
        minimum=0,
        maximum=4,
        tickCount=5,
    )

    assert axis_x is not None
    assert axis_y is not None
    assert isinstance(axis_x, QValueAxis)
    assert isinstance(axis_y, QValueAxis)

    assert axis_x.min() == 0
    assert axis_x.max() == 2

    # --- QChart helper ---
    chart = makeChart(
        title="Test chart",
        series=series,
        axisX=axis_x,
        axisY=axis_y,
    )

    assert chart is not None
    assert isinstance(chart, QChart)

    # Le chart doit contenir la série
    assert series in chart.series()
