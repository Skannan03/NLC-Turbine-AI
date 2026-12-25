# Phase 7.2 dashboard upgrade (no SQL)

Copy `dashboard/*.py` and `utils/storage.py` into the corresponding folders of your main project. Keep existing trained models and data.

In `app.py`, replace the existing `elif page == 'Simulator':` branch with:

```python
elif page == 'Simulator':
    from dashboard.live_simulator import render
    render(ROOT)
```

For the existing `Maintenance` branch, replace its contents with:

```python
elif page == 'Maintenance':
    from dashboard.maintenance import render
    render(str(row.turbine_id))
```

Add `Model Performance` to the sidebar page list and add:

```python
elif page == 'Model Performance':
    from dashboard.model_performance import render
    render(ROOT)
```

Run `python -m streamlit run app.py`. Start/Pause/Reset use Streamlit session state; the simulation advances one minute per selected delay, using real trained models and synthetic fault injection. It stops at the dataset end. Maintenance notes persist locally in JSON but are not safe for concurrent writes or durable public-cloud storage. The simulation is a replay, not a physics-validated digital twin.
