# Phase 1 generated dataset summary

- Records: 50,000
- Columns: 12
- Frequency: one minute
- Start: 2026-01-01 00:00:00
- End: 2026-02-04 17:19:00
- Simulated event rows: 5,017
- Fault/event rate: 10.03%

## Event distribution

fault_type
normal                  44983
lubrication_issue        1250
excessive_vibration      1249
bearing_overheating      1249
pressure_instability     1249
sensor_spike               20

## Missing values

timestamp               0
turbine_id              0
bearing_temp_c         87
vibration_mm_s         87
shaft_speed_rpm        95
steam_pressure_bar    117
oil_temp_c            125
oil_pressure_bar      100
turbine_load_mw       100
fault_label             0
fault_type              0
data_quality_flag       0

## Numeric summary

       bearing_temp_c  vibration_mm_s  shaft_speed_rpm  steam_pressure_bar  oil_temp_c  oil_pressure_bar  turbine_load_mw  fault_label
count       49913.000       49913.000        49905.000           49883.000   49875.000         49900.000        49900.000      50000.0
mean           63.185           1.623         3000.015             105.021      43.108             4.184          145.063          0.1
std             1.330           0.349            3.295               1.473       0.925             0.132            9.371          0.3
min            52.810           1.128         2981.244              93.148      39.669             2.901          119.736          0.0
25%            62.282           1.488         2997.925             104.118      42.493             4.147          137.219          0.0
50%            63.108           1.565         2999.979             105.018      43.062             4.198          145.120          0.0
75%            63.965           1.650         3002.080             105.912      43.642             4.247          152.895          0.0
max            76.984           6.278         3019.809             120.753      49.715             4.491          171.844          1.0

> Synthetic demonstration data only; not NLC operational data.