# Library naming

## Libraries

Names start with `!` (they appear first in KiCad and stay separate from its own libraries).

```
!category_detail        e.g.  !resistors_0603   !capacitors_tantalum   !MCU
```

## Components

```
ID_data1_data2_data3       most important data first, separated by _
```

`ID` is the part identifier: `R`, `C`, `LED`, `MCU`...

## Required fields

Every component must be ready to order.

| Field | Content |
|---|---|
| Reference | `R`, `C`, `LED`, `MCU`... |
| Value | `14k`, `3k2`, `33u`, `ESP32-S3-WROOM-1`... |
| Footprint | From our footprint library |
| Datasheet | Link |
| Description | Details not in the name |
| Manufacturer | |
| Supplier | Mouser, DigiKey... |
| SPN | The **supplier's** part number, not the manufacturer's |
| Status | Done / Doing / Empty: shows in the BOM what still needs filling in |

## SMD resistors

```
R_value_(type)_(tol)_(PPM)              e.g.  R_120k_THN_0.1%_25PPM
```

Size is not in the name: one library per size.

| Type | Meaning | Omit when |
|---|---|---|
| `THK` | Thick film | Always omitted (default) |
| `THN` | Thin film | |
| `MET` | Metal foil | |
| `WRW` | Wirewound | |
| `CAR` | Carbon film | |

- Tolerance: omit if 1%.
- PPM: omit if not a precision resistor.

Description (everything always declared, PPM only if precision):

```
size value tolerance type (PPM)         e.g.  0603 120k 0.1% thin film 25PPM
```

## Capacitors

```
C_value_(size)_maxV_(dielectric)        e.g.  C_100u_1017_35V
```

| Type | Library | Size in the name |
|---|---|---|
| Ceramic | One per size | Omitted |
| Electrolytic | `!capacitors_electrolytic` | Diameter x height in mm, e.g. `1017` |
| Tantalum | `!capacitors_tantalum` | Case code |
| Others | One each | |

Description:

```
type value size tolerance maxV (dielectric)          e.g.  Ceramic 100n 0603 10% 50V
```

## New kinds of components

Follow the same pattern and fill in every required field. Where the rules don't say, use common sense.
