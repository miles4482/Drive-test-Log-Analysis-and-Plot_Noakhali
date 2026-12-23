# Noakhali Drive-Test Log Analysis and Plot

Noakhali Robi drive-test report. Standing rules are in `AGENTS.md`.

## Sources

- Idle: `Noakhali_Idle.part1.rar` through `Noakhali_Idle.part4.rar`
- Active: `Data_active_session ID_Chandpur_Noakhali.rar`
- Calls: `Call dropped & failed_Noakhali.xlsx`
- Call setup: `Call Setup Time_CST dial to alert_Noakhali.xlsx`
- System dump: `System DUMP.xlsb`
- Voice Layer 3: `volte dropped calls_layer3.rar` and `volte failed calls_layer3.rar`
- Data Layer 3 is not in this repository.

## Rebuild

```text
python generate_excel_report.py
python generate_excel_report.py advise
python add_idle_area_maps.py
python build_cst_rca.py
python build_csfb_rca.py
python publish_report_v241.py
python publish_noakhali_layers.py
python publish_cst_analysis.py
python publish_csfb_v251.py
python build_feeder.py
python build_summary_ppt.py
python build_web_map.py
python validate_xlsx_package.py output/Noakhali_DriveTest_Report_v1.00.xlsx
```

Published files:

- `output/Noakhali_DriveTest_Report_v1.00.xlsx`
- `output/Noakhali_DriveTest_Summary_v1.00.pptx`
- `output/Noakhali_DriveTest_Web_v1.00.zip`
