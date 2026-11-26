SILENCE5 FT90 VISUAL EDITOR v01  |  23 November 2026
====================================================
RESEARCH STATUS: FT90 diagnostic scenario only. Not a validated baseline.

EXACT INSTALLATION
  Save downloaded ZIP to C:\Users\Administrator\Downloads\Silence5_FT90_Visual_Editor_v01.zip
  Extract the entire ZIP into
  C:\Users\Administrator\PyCharmMiscProject\ESTIFANOS_LEGEHAR_ADAPTIVE_SIGNAL_CONTROL\Silence5_OSM_Rebuild\03_Traffic_Signals\
  such that all seven package files are under
  ...\03_Traffic_Signals\Silence5_FT90_Visual_Editor_v01\

CONTENTS
  Silence5_FT90_Visual.netecfg    NetEdit configuration for editing signals and inspecting routes
  Silence5_FT90_Visual.sumocfg    SUMO-GUI simulation configuration for observing moving vehicles
  Silence5_FT90_working.net.xml  Independent copy of current 23-Nov network
  Silence5_8506_working.rou.xml  Independent copy of 8,506 assigned vehicle definitions
  Open_NetEdit.ps1               Launch NetEdit 1.27.1 with local working inputs
  Open_SumoGUI.ps1               Launch SUMO-GUI 1.27.1 with local working inputs
  README.txt                     This file

All copied files initially match actual uploaded current versions:
  network SHA-256: 6fa7dab25778266dbc01617dacdd765e68f1a6145c23e5a6d83f307edecd8d4d
  demand SHA-256: 45ca1486f15efc5991bf679d35fc132adc5391bc145c866882f846605a3b29ba
  signal cycles: Legehar 90 s, St.Joseph 90 s, St.Stephen 90 s; offsets all 0.
  8,506 vehicle definitions. 81 distinct routes.

HOW TO USE
  In the same directory as these files, run:
    powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\Open_NetEdit.ps1
  NetEdit: Network mode (F2), traffic light mode (T); click signalized junction;
  inspect phase table and current durations. Switch to Demand mode (F3) to inspect routes/vehicles.
  For current vehicle positions use SUMO-GUI instead:
    powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\Open_SumoGUI.ps1
  Click Play and zoom in. Right-click a vehicle -> Show Parameters / track vehicle.

CAUTION
  Only 'working' network and demand copies can be modified from this editor.
  Changing the traffic-light phase duration will change the working network,
  and running SUMO-GUI again will use these new timings. Record program changes.
  Do NOT describe edited timing as validated or sourced solely from the cycle length.
  Neither the original network nor original 8,506 demand file is modified by this package.
  The GUI configuration intentionally creates no tripinfo or summary output.

The 188-second cycle is NOT installed here; this remains the 90-second diagnostic reference.
We have not executed the launcher on Windows SUMO 1.27.1 in this environment.