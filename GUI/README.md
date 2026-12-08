# MedTrack GUI (CustomTkinter)

    pip install -r requirements.txt
    python main.py

    main.py                  window, sidebar, page switching, dark mode, roles
    gui/theme.py             colours + fonts
    gui/components.py        logo, shadow Card, buttons, DataTable, toast, dialogs
    gui/<screen>.py          login, dashboard, medicines, inventory, suppliers,
                             purchases, sales, alerts, reports
    services/data_service.py bridge to ../Backend (the only thing screens call)
