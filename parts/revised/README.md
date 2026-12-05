# PowerLenz enclosure, revision I

A sleeve open at both ends with a pull-out cartridge, built around the existing board (`../PowerLenz (1)/final_dfp_cadmodel.STEP`).
The original SolidWorks files are unchanged.
**Design draft: fit not checked, not printed, not safety-reviewed. Do not connect to mains.**

Outside size 221 x 122 x 38 mm (without connectors).

| File | Use |
|---|---|
| `powerlenz-assembly.step` | Whole product for FreeCAD or SolidWorks |
| `powerlenz-sleeve.step`, `powerlenz-cartridge.step` | The two printed parts |
| `sleeve.stl`, `cartridge.stl`, `window-*.stl` | 3D printing (print the windows in clear) |
| `renders/` | Assembled, both ends, underside and cartridge-out views |
| `enclosure.py` | Source: `~/.local/share/cad-venv/bin/python enclosure.py` |

## Layout

- **Power end (far plate):** 3-pin IEC C14 inlet beside the board's mains terminal (J1), used with a detachable cord.
- **Sensor end (locking cap):** clamp lead through a PG7 gland beside J2, and a 2.4 GHz SMA antenna.
- **Top:** Sixteen Amps symbol with the PowerLenz name, and three light windows: Power, Wi-Fi, Alert.
- **Cartridge:** cap, board tray, far plate and LED arm in one part. The board screws to four posts with M3 self-tapping screws.
- **Base screws:** four countersunk M3 x 8 screws from underneath stop the cartridge sliding. Remove them before releasing the latches.
- **Latches:** four snap barbs on the cap. Push thin pins through the release holes to free them. `ONE_TIME = True` omits the holes.

## Parts to buy

C14 snap-in inlet and power cord, PG7 gland, SCT-013-000 clamp, ESP32-S3-DevKitC-1U, U.FL to SMA pigtail and antenna,
3 x 3 mm LEDs (green, amber, red) with resistors, 4 x M3 self-tapping screws (board), 4 x countersunk M3 x 8 self-tapping screws (base).

## Status LEDs (not yet in the circuit)

| LED | DevKitC J1 pin | Series resistor |
|---|---|---|
| Power (green) | 1 (3V3) | 1 kΩ |
| Wi-Fi (amber) | 8 (IO15) | 330 Ω |
| Alert (red) | 9 (IO16) | 330 Ω |

Return all three to ground (pin 22). Choose resistors from the bought LEDs' datasheets.

## Check before printing

- Collisions, sliding, latch strength and the narrow tray strips beside the latch slots are unverified.
- Match every cutout to the bought parts; the clamp's outside size is approximate.
- Internal mains wires are not modelled. Their routing, terminal insulation, the earth pin, creepage and heat need a qualified review.
- Use flame-retardant material (UL 94 V-0). Never connect USB while on mains.
