import pandas as pd

from app.main import build_figure, build_kpis, build_sample_data, compute_view, create_app


def test_app_instantiates_offline():
    app = create_app(data=build_sample_data(), is_live=False)
    assert app is not None
    assert app.layout is not None


def test_compute_view_base100_starts_at_100():
    df = build_sample_data()
    view = compute_view(df, period="1A", metric="base100")
    assert not view.empty
    assert abs(view.iloc[0]["^GSPC"] - 100.0) < 1e-9
    assert abs(view.iloc[0]["JPM"] - 100.0) < 1e-9
    assert abs(view.iloc[0]["GS"] - 100.0) < 1e-9


def test_empty_data_shows_explicit_message():
    empty = pd.DataFrame()
    fig = build_figure(empty, period="1A", metric="base100")
    assert len(fig.layout.annotations) == 1
    kpis = build_kpis(empty, period="1A")
    assert "indisponibles" in str(kpis[0].children).lower()
