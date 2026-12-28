<div align="center">

# ABC Emergency Map Card

### Interactive Emergency Incident Map for Home Assistant

The visual editor uses a native provider selector for broad Home Assistant frontend compatibility. No remote basemap is enabled by default; the card shows a neutral "No basemap" label rather than a warning. Card interface messages follow the Home Assistant language setting; French is supported.

[![GitHub Release](https://img.shields.io/github/release/troykelly/lovelace-abc-emergency-map.svg?style=for-the-badge)](https://github.com/troykelly/lovelace-abc-emergency-map/releases)
[![GitHub Activity](https://img.shields.io/github/commit-activity/y/troykelly/lovelace-abc-emergency-map.svg?style=for-the-badge)](https://github.com/troykelly/lovelace-abc-emergency-map/commits/main)
[![License](https://img.shields.io/github/license/troykelly/lovelace-abc-emergency-map.svg?style=for-the-badge)](LICENSE)

[![Leaflet](https://img.shields.io/badge/Leaflet-1.9.4-199900.svg?style=for-the-badge&logo=leaflet)](https://leafletjs.com/)

**A custom Lovelace card that displays Australian emergency incidents on an interactive map with polygon boundaries, animations, and the Australian Warning System color scheme.**

<!-- ha-marketplace:exclude-start -->
### Quick Install

[![Open ABC Emergency Map Card in Marketplace](https://my.home-assistant.io/badges/marketplace_repository.svg)](https://my.home-assistant.io/redirect/marketplace_repository/?owner=troykelly&repository=lovelace-abc-emergency-map&category=plugin)

[Legacy HACS](docs/getting-started.md#hacs-legacy) · [Manual installation](docs/getting-started.md#manual-installation)
<!-- ha-marketplace:exclude-end -->

[Getting Started](docs/getting-started.md) | [Configuration](docs/configuration.md) | [Features](docs/features.md) | [Troubleshooting](docs/troubleshooting.md)

---

</div>

## Screenshots

These images show release v1.2.52 in Home Assistant 2026.12.1. **All data is synthetic. These are not real warnings.** The cards use `tile_provider: none` (the default), so they show no basemap.

### Native source selection

**Native source:** `native_geo_location_sources` selects `geo_location` entities by their exact `source` value.

<img src="docs/images/screenshot-native-source.webp" alt="Synthetic card with a native source: two warning areas, two markers and an incident list" width="400">

### Legacy sensor list selection

**Legacy sensor list:** `geo_location_sources` selects the incidents that a sensor lists.

<img src="docs/images/screenshot-sensor-list.webp" alt="Synthetic card with a sensor list: two warning areas, two markers and an incident list" width="400">

### Grouped markers

With `group_markers: true`, warnings at the same point share one control. The control opens a list. These examples use different synthetic data from the other images, and include one synthetic device.

#### Grouped, wide card

**Grouped, wide:** the list for location A is open below the map.

<img src="docs/images/screenshot-grouped.webp" alt="Synthetic grouped card with an open list of two warnings at one location" width="600">

#### Grouped, narrow screen

**Grouped, narrow:** the same configuration and data as the wide card, on a narrow screen.

<img src="docs/images/screenshot-grouped-narrow.webp" alt="The same grouped card on a narrow screen" width="300">

### Narrow screen without grouping

**Not grouped, narrow:** the native source card with its incident list below the map.

<img src="docs/images/screenshot-native-source-narrow.webp" alt="Synthetic native source card on a narrow screen with the incident list below the map" width="300">

### Source states

**Safety note:** neither state below shows that an area is safe.

#### Empty list

**Empty:** the sensor list has no incidents, and the card reports "No incidents".

<img src="docs/images/screenshot-empty.webp" alt="Synthetic card that reports No incidents" width="360">

#### Unavailable list

**Unavailable:** the sensor is unavailable, so incident coverage may be incomplete.

<img src="docs/images/screenshot-unavailable.webp" alt="Synthetic card that reports an unavailable source and possibly incomplete coverage" width="360">

---

## Why This Card?

Home Assistant's native map card only supports **point markers**. Emergency incidents often have **polygon boundaries** (fire perimeters, flood zones, storm cells) that are critical for situational awareness.

This card uses [Leaflet.js](https://leafletjs.com/) to render those polygons while maintaining full compatibility with standard Home Assistant map card features.

| Feature | Native HA Map | ABC Emergency Map Card |
|---------|---------------|------------------------|
| Point markers | Yes | Yes |
| Entity tracking | Yes | Yes |
| Zone display | Yes | Yes |
| History trails | Yes | Yes |
| **Polygon boundaries** | No | **Yes** |
| **Alert level colors** | No | **Yes** |
| **Incident animations** | No | **Yes** |
| **Severity-based layering** | No | **Yes** |

---

## Features

Incident point and polygon popups show the same source details: warning level, agency,
event type, optional status, and source `updated` time in UTC (labelled `UTC`). Missing
or unrecognized severity and missing, invalid, or timezone-free source time show
**Unknown**. Home Assistant state update time is not report freshness. Distance
appears only with a finite value and supplied units.
Unknown severity is drawn in neutral grey (#616161) on the popup, marker and polygon,
never in the Information blue. Incident point markers use the same severity colour as
polygons, including your `alert_colors` and `alert_color_preset` settings.
On a narrow map (480px or less), opening a polygon popup pans the map (it never zooms) so the
lower and side edges of the boundary stay visible. Large polygons that do not fit are left in place.

### Emergency Incident Display
- **Polygon Rendering** - Incident boundaries displayed as actual polygons, not just points
- **Australian Warning System Colors** - Severity-based coloring (Emergency Warning, Watch and Act, Advice, Information)
- **Severity Layering** - Higher severity incidents render on top for visibility
- **Smooth Transitions** - Morphing polygon boundaries when incidents update

### Animations
- **Pulse Effects** - New incidents glow/pulse to draw attention
- **Update Animations** - Visual feedback when incident data changes
- **Badge Notifications** - Incident count on the map

### Home Assistant Integration
- **Entity Markers** - Display person, device_tracker, and geo_location entities
- **Zone Rendering** - Show Home Assistant zones as circles
- **View in another map** - Person, device and zone popups can open the place in Apple Maps, an Android maps app or OpenStreetMap, view only (see [Features](docs/features.md#view-in-another-map))
- **History Trails** - Display entity movement history
- **Theme Support** - Auto-detects HA theme (light/dark)

### Accessibility & UX
- **WCAG 2.1 AA Compliant** - Keyboard navigation, screen reader support
- **Responsive Design** - Works on mobile, tablet, and desktop
- **Visual Editor** - Full configuration UI in Lovelace
- **Reduced Motion** - Respects user preferences

---

## Quick Start

Install and configure the separate [ABC Emergency integration](https://github.com/troykelly/homeassistant-abcemergency#readme) for incident data.

<!-- ha-marketplace:exclude-start -->
### Install the card

Choose one method in the step-by-step [installation guide](docs/getting-started.md#installation):

- **[Home Assistant Marketplace](docs/getting-started.md#home-assistant-marketplace-recommended)** (recommended): On Home Assistant 2026.11 or later, use **Settings** > **Marketplace** > **Add from link**. This card is not in the catalog. Home Assistant 2026.12 or later can install the ZIP; 2026.11 uses the standalone JavaScript file.
- **[HACS](docs/getting-started.md#hacs-legacy)**: Use the legacy single-file build on older Home Assistant installations with HACS. If you upgrade Home Assistant, [let Marketplace migrate your HACS install](docs/getting-started.md#move-an-existing-hacs-install-to-marketplace).
- **[Manual installation](docs/getting-started.md#manual-installation)**: Download and register the standalone JavaScript file if you do not want to use a store.
<!-- ha-marketplace:exclude-end -->

### Basic Configuration

```yaml
type: custom:abc-emergency-map-card
title: Emergency Map
geo_location_sources:
  - sensor.abc_emergency_YOUR_INSTANCE_incidents_total
```

Replace `YOUR_INSTANCE` with your ABC Emergency integration instance name (e.g., `auremer`, `treehouse`).

> **Important:** You must configure `geo_location_sources` to specify which ABC Emergency sensor provides the incident data. Without this, no incidents will be displayed.

---

## Configuration Options

### Common Options

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| `title` | string | - | Card title |
| `entities` | string[] | - | Entities to display (person, device_tracker) |
| `default_zoom` | number | 10 | Initial zoom level (1-20) |
| `hours_to_show` | number | 24 | Hours of history to display |
| `dark_mode` | string | auto | Theme mode: `auto`, `light`, `dark` |

### Display Options

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| `show_zones` | boolean | true | Show Home Assistant zones |
| `show_warning_levels` | boolean | true | Show ABC Emergency polygons |
| `show_legend` | boolean | true | Show the expandable **Warning levels** key below the map |
| `show_history` | boolean | false | Show entity movement trails |
| `show_badge` | boolean | true | Show incident count badge |
| `group_markers` | boolean | false | Keep warnings and people at the same place reachable ([details](docs/configuration.md#grouped-markers)) |
| `auto_fit` | boolean | true | Auto-zoom to show all entities |

### Dynamic Entity Discovery

Use `geo_location_sources` to dynamically discover incidents from ABC Emergency sensors:

```yaml
type: custom:abc-emergency-map-card
title: Watch & Act Incidents
geo_location_sources:
  - sensor.abc_emergency_auremer_watch_and_acts
```

See the [full configuration reference](docs/configuration.md) for all 40+ options.

---

## Australian Warning System

Open **Warning levels** below the map to match incident pins to their meanings. The card uses its own symbols so you can tell levels apart without relying on color. The default colors are:

| Level | Pin symbol | Color | Meaning |
|-------|------------|-------|---------|
| **Emergency Warning** | Triangle with `!` | Red (#cc0000) | You are in immediate danger and need to take action now |
| **Watch and Act** | Diamond with `!` | Orange (#ff6600) | Conditions are changing – start taking action |
| **Advice** | `!` alone | Yellow (#ffcc00) | An incident is occurring – stay informed |
| **Information** | Circled `i` | Blue (#3366cc) | General information about an event |
| **Unknown** | `?` | Grey | The source gives no recognised level |

For more details, see [Australian Warning System reference](docs/australian-warning-system.md).

---

## Keyboard Navigation

When the map is focused:

| Key | Action |
|-----|--------|
| Arrow keys | Pan the map |
| `+` / `-` | Zoom in/out |
| `Home` | Reset view to fit all content |
| `Escape` | Close an open incident popup and return focus to its row or marker. On a list row, `Escape` closes only the popup that row opened |

Person, device and incident markers open with `Enter` or `Space`. Each warning polygon has a named keyboard opener that shows a severity label only while it has focus. `Enter` or `Space` on the popup close control, and `Escape`, return focus to the opener you used. A marker never leaves its geographic place. When the focused marker is hidden, for example under an open popup, a separate `Keyboard selection: <name>` button (`Sélection au clavier : <name>` in French) shows the selection; it opens the same popup, and keyboard focus stays on the marker.

---

## Cast Compatibility

This card includes experimental support for Google Cast devices (Chromecast, Nest Hub). If you experience issues when casting:

- The card will automatically try fallback CDNs if the primary fails
- Cast-specific error messages will help diagnose issues
- For maximum compatibility, consider using the built-in Home Assistant `map` card for Cast dashboards

See [Troubleshooting](docs/troubleshooting.md) for Cast-specific solutions.

---

## Documentation

- [Getting Started Guide](docs/getting-started.md) - First-time setup
- [Configuration Reference](docs/configuration.md) - All configuration options
- [Features Documentation](docs/features.md) - Detailed feature explanations
- [Troubleshooting](docs/troubleshooting.md) - Common issues and solutions
- [Generic GeoJSON Guide](docs/generic-geojson.md) - Using with non-ABC sources
- [Example Configurations](docs/examples/) - Copy-paste examples

---

## Development

```bash
pnpm install      # Install dependencies
pnpm run dev      # Build with watch
pnpm run build    # Production build
pnpm run lint     # ESLint
pnpm run typecheck # TypeScript check
```

See [CONTRIBUTING.md](CONTRIBUTING.md) for contribution guidelines.

---

## Safety Notice

> **This card is for informational purposes only.**
>
> Always follow official emergency services advice. Do not rely solely on this card for emergency decisions. If you are in danger, call **000** (Australia) immediately.
>
> For official emergency information, visit [ABC Emergency](https://www.abc.net.au/emergency) or your state emergency services.

---

## Related Projects

- [ABC Emergency Integration](https://github.com/troykelly/homeassistant-abcemergency) - The backend integration that provides incident data

---

## License

Apache License 2.0 - see [LICENSE](LICENSE) for details.

---

<div align="center">

**Made with care for the Australian Home Assistant community**

*This project is not affiliated with or endorsed by the Australian Broadcasting Corporation (ABC) or any emergency services agency.*

</div>
