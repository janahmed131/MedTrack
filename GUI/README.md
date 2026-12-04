# MedTrack – Pharmacy Management (CustomTkinter GUI)

## Run
    pip install -r requirements.txt
    python main.py            # login: admin / 1234

## Structure
    main.py                 window, sidebar, page navigation, dark-mode switch
    gui/theme.py            colours + fonts (change the whole look here)
    gui/components.py       logo, shadow Card, buttons, DataTable, toast, dialogs
    gui/login.py ... reports.py   one file per screen
    backend/sample_data.py  temporary data; replace with real database functions
