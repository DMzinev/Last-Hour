# The measured Galileo report: a bridge over the Yantra, Gabrovo (task T6d)

- What: one position measured by a team member's phone on a bridge over the Yantra river in Gabrovo, on
  28 Nov 2026 between 14:04 and 14:08 (EET). It serves requirement X7 (one report of kind `measured` with
  Galileo satellites above zero) and is handed to Dimitar for `dimitar/scenarios/gabrovo-hypothetical/records.json`.
- Source: nine screenshots of a satellite-status app, read by Ivan's assistant on 28 Nov 2026. They stay outside
  the repository (`Documents/Images`), as raw material (requirement X6). Which bridge: Ivan, in chat ("Galileo
  from Gabrovo over Yantra river").
- Label: Observed (the phone's own fix). The position error is the app's own estimate ("E H/V Acc"), not checked
  against a surveyed point.

## The five fixes that show a position

| Time | Latitude | Longitude | Horizontal error (app's estimate) | Satellites used / seen | Galileo used (E1) |
|---|---|---|---|---|---|
| 14:04:08 | 42.8767066 | 25.3185334 | 7.1 m | 36 / 37 | 8: E4, E5, E6, E16, E23, E26, E28, E31 |
| 14:05:52 | 42.8766820 | 25.3185644 | 5.6 m | 34 / 36 | 7: E4, E5, E6, E23, E26, E28, E31 |
| 14:06:05 | 42.8766820 | 25.3185644 | 4.1 m | 27 / 34 | 6: E4, E5, E6, E23, E28, E31 |
| 14:07:01 | 42.8766856 | 25.3185663 | 3.6 m | 26 / 33 | 5: E4, E5, E6, E23, E31 |
| 14:08:02 | 42.8766694 | 25.3185401 | 4.1 m | 25 / 34 | 6: E4, E5, E6, E16, E23, E31 |

- GPS, GLONASS and BeiDou were also used in every fix. No SBAS (augmentation) satellite was available.
- All five positions lie within about 4 m of each other: the phone stood still.
- The other four screenshots show only satellite lists (14:04, 14:06, 14:07, 14:08), no position.
- Nothing here checks that the signals were genuine, and the Galileo high-accuracy service was not used
  (requirement H3).

## The row for `records.json`

The fix with the smallest error, 14:07:01. Two fields are left for others; they are not guessed:

```json
{
  "section": null,
  "lat": 42.8766856,
  "lon": 25.3185663,
  "status": null,
  "kind": "measured",
  "source": "Phone fix on a Yantra bridge in Gabrovo, 28 Nov 2026 14:07:01 EET; docs/experiments/2026-11-28-galileo-report-yantra-bridge.md",
  "time": "2026-11-28 14:07:01",
  "position_error_m": 3.6,
  "interference": null,
  "satellite_systems": ["GPS", "GLONASS", "Galileo", "BeiDou"],
  "galileo_satellites": 5
}
```

- `section`: the id of the bridge's section in the Gabrovo network. Dimitar, when the folder exists.
- `status`: open or closed in the hypothetical scenario. To be decided by the team; the real bridge was not flooded.
- `interference`: the app shows no interference indicator, so it is unknown, not "false".
