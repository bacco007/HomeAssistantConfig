# 🏠 TBSmartHome - Home Assistant Configuration 🏠

This is my [Home Assistant](https://www.home-assistant.io/) configuration - based on many of the other great configurations are out there (and listed below).  I live in ![Australia](http://flags.ox3.in/mini/au.png) so some of what you find here may not be relevent, or you may have access to better (and probably cheaper) ways.  It's very much a work-in-progress, but feel free to steal ideas or code to use for your own setup

_Please :star: this repo if you find it useful_

| My Config | Contact Me |
| :---: | :---: |
| [![Home Assistant Version][ha-version-shield]][ha-version] | [![Home Assistant Community Forum][ha-community-shield]][ha-community] |
| [![Github Action Status][github-build-status-shield]][github-build-status] | [![Twitter][social-twitter-shield]][social-twitter] |
| [![Last Commit][github-last-commit]][github-master] | | ![Mastodon Follow](https://img.shields.io/mastodon/follow/000451950?domain=https%3A%2F%2Fmastodon.social) |
| [![GitHub Activity][commits-shield]][commits] |  |
| [![Github Stars][github-stars-shield]][github-stars] | |

[![Buy me a coffee][buymeacoffee-shield]][buymeacoffee]

---

## Menu

<!-- START doctoc generated TOC please keep comment here to allow auto update -->
<!-- DON'T EDIT THIS SECTION, INSTEAD RE-RUN doctoc TO UPDATE -->
<details>
<summary>Details</summary>

- [TL;DR](#tldr)
- [Stats](#stats)
- [Integrations Used](#integrations-used)
- [Screenshots](#screenshots)
- [Licence](#licence)

</details>
<!-- END doctoc generated TOC please keep comment here to allow auto update -->
---

## TL;DR

This is my Home Assistant config - documentation isn't my strongest skill, so if you've got any questions, feel free to reach out via GitHub issues, the HA Forums or on Twitter (X) or Mastodon (my usernames there are the same as my github username)

| [Menu](#menu) |

---

## Stats

_Stats as at 07:35, unknown_

| Stat | Qty |
| ---|--- |
| HA Version | 2027.1.0b0 |
| No. Integrations | 217 |
| No. Custom Integrations | 91 |
| No. Entities | 6299 |
| No. Sensors | 4583 |
| No. Automations | 98 |

<details>
<summary>Expand Entity Breakdown</summary>

Type | Qty
-- | --
Air quality | 0
Alarm control panels | 0
Areas | 9
Binary sensors | 378
Buttons | 129
Calendars | 105
Cameras | 0
Climate | 3
Covers | 0
Dates | 0
Date/times | 0
Device trackers | 84
Devices | 650
Fans | 4
Humidifiers | 0
Images | 5
Input booleans | 32
Input buttons | 0
Input date/times | 3
Input numbers | 24
Input selects | 7
Input texts | 9
Lights | 17
Locks | 0
Media players | 16
Numbers | 59
Persistent notifications | 5
Persons | 4
Remotes | 8
Scenes | 2
Scripts | 20
Selects | 44
Sensors | 4583
Sirens | 0
Speech-to-text | 1
Suns | 1
Switches | 147
Texts | 15
Times | 0
Text-to-speech | 1
Update | 210
Vacuums | 0
Water heaters | 0
Weather | 13
Zones | 4
</details>

| [Menu](#menu) |

---

## Integrations Used

Here is a list of all the integrations I use, including any Custom Components (which are also listed below)


<details><summary>717 Integrations</summary>

| Name |
| --- |
| [abcemergency](https://www.home-assistant.io/components/abcemergency) |
| [abcemergency.binary_sensor](https://www.home-assistant.io/components/abcemergency.binary_sensor) |
| [abcemergency.geo_location](https://www.home-assistant.io/components/abcemergency.geo_location) |
| [abcemergency.sensor](https://www.home-assistant.io/components/abcemergency.sensor) |
| [adaptive_lighting](https://www.home-assistant.io/components/adaptive_lighting) |
| [adaptive_lighting.number](https://www.home-assistant.io/components/adaptive_lighting.number) |
| [adaptive_lighting.switch](https://www.home-assistant.io/components/adaptive_lighting.switch) |
| [adguard](https://www.home-assistant.io/components/adguard) |
| [adguard.sensor](https://www.home-assistant.io/components/adguard.sensor) |
| [adguard.switch](https://www.home-assistant.io/components/adguard.switch) |
| [adguard.update](https://www.home-assistant.io/components/adguard.update) |
| [adsb_station](https://www.home-assistant.io/components/adsb_station) |
| [adsb_station.binary_sensor](https://www.home-assistant.io/components/adsb_station.binary_sensor) |
| [adsb_station.button](https://www.home-assistant.io/components/adsb_station.button) |
| [adsb_station.event](https://www.home-assistant.io/components/adsb_station.event) |
| [adsb_station.geo_location](https://www.home-assistant.io/components/adsb_station.geo_location) |
| [adsb_station.sensor](https://www.home-assistant.io/components/adsb_station.sensor) |
| [adsb_station.text](https://www.home-assistant.io/components/adsb_station.text) |
| [adsb_tracker](https://www.home-assistant.io/components/adsb_tracker) |
| [adsb_tracker.binary_sensor](https://www.home-assistant.io/components/adsb_tracker.binary_sensor) |
| [adsb_tracker.device_tracker](https://www.home-assistant.io/components/adsb_tracker.device_tracker) |
| [adsb_tracker.sensor](https://www.home-assistant.io/components/adsb_tracker.sensor) |
| [aemo_nem](https://www.home-assistant.io/components/aemo_nem) |
| [aemo_nem.binary_sensor](https://www.home-assistant.io/components/aemo_nem.binary_sensor) |
| [aemo_nem.sensor](https://www.home-assistant.io/components/aemo_nem.sensor) |
| [ai_task](https://www.home-assistant.io/components/ai_task) |
| [air_quality](https://www.home-assistant.io/components/air_quality) |
| [alarm_control_panel](https://www.home-assistant.io/components/alarm_control_panel) |
| [alert](https://www.home-assistant.io/components/alert) |
| [analytics](https://www.home-assistant.io/components/analytics) |
| [anniversaries](https://www.home-assistant.io/components/anniversaries) |
| [anniversaries.calendar](https://www.home-assistant.io/components/anniversaries.calendar) |
| [anniversaries.sensor](https://www.home-assistant.io/components/anniversaries.sensor) |
| [api](https://www.home-assistant.io/components/api) |
| [apple_homeview](https://www.home-assistant.io/components/apple_homeview) |
| [apple_homeview.media_player](https://www.home-assistant.io/components/apple_homeview.media_player) |
| [apple_homeview.remote](https://www.home-assistant.io/components/apple_homeview.remote) |
| [apple_tv](https://www.home-assistant.io/components/apple_tv) |
| [apple_tv.binary_sensor](https://www.home-assistant.io/components/apple_tv.binary_sensor) |
| [apple_tv.media_player](https://www.home-assistant.io/components/apple_tv.media_player) |
| [apple_tv.remote](https://www.home-assistant.io/components/apple_tv.remote) |
| [application_credentials](https://www.home-assistant.io/components/application_credentials) |
| [armadarr](https://www.home-assistant.io/components/armadarr) |
| [armadarr.binary_sensor](https://www.home-assistant.io/components/armadarr.binary_sensor) |
| [armadarr.button](https://www.home-assistant.io/components/armadarr.button) |
| [armadarr.calendar](https://www.home-assistant.io/components/armadarr.calendar) |
| [armadarr.sensor](https://www.home-assistant.io/components/armadarr.sensor) |
| [assist_pipeline](https://www.home-assistant.io/components/assist_pipeline) |
| [assist_satellite](https://www.home-assistant.io/components/assist_satellite) |
| [astroweather](https://www.home-assistant.io/components/astroweather) |
| [astroweather.binary_sensor](https://www.home-assistant.io/components/astroweather.binary_sensor) |
| [astroweather.sensor](https://www.home-assistant.io/components/astroweather.sensor) |
| [astroweather.weather](https://www.home-assistant.io/components/astroweather.weather) |
| [aus_space_weather](https://www.home-assistant.io/components/aus_space_weather) |
| [aus_space_weather.binary_sensor](https://www.home-assistant.io/components/aus_space_weather.binary_sensor) |
| [aus_space_weather.sensor](https://www.home-assistant.io/components/aus_space_weather.sensor) |
| [auth](https://www.home-assistant.io/components/auth) |
| [automation](https://www.home-assistant.io/components/automation) |
| [awtrix_ng](https://www.home-assistant.io/components/awtrix_ng) |
| [awtrix_ng.binary_sensor](https://www.home-assistant.io/components/awtrix_ng.binary_sensor) |
| [awtrix_ng.button](https://www.home-assistant.io/components/awtrix_ng.button) |
| [awtrix_ng.light](https://www.home-assistant.io/components/awtrix_ng.light) |
| [awtrix_ng.notify](https://www.home-assistant.io/components/awtrix_ng.notify) |
| [awtrix_ng.sensor](https://www.home-assistant.io/components/awtrix_ng.sensor) |
| [awtrix_ng.switch](https://www.home-assistant.io/components/awtrix_ng.switch) |
| [backup](https://www.home-assistant.io/components/backup) |
| [backup.event](https://www.home-assistant.io/components/backup.event) |
| [backup.sensor](https://www.home-assistant.io/components/backup.sensor) |
| [battery](https://www.home-assistant.io/components/battery) |
| [bayesian.binary_sensor](https://www.home-assistant.io/components/bayesian.binary_sensor) |
| [binary_sensor](https://www.home-assistant.io/components/binary_sensor) |
| [blitzortung](https://www.home-assistant.io/components/blitzortung) |
| [blitzortung.geo_location](https://www.home-assistant.io/components/blitzortung.geo_location) |
| [blitzortung.sensor](https://www.home-assistant.io/components/blitzortung.sensor) |
| [blueprint](https://www.home-assistant.io/components/blueprint) |
| [bluetooth](https://www.home-assistant.io/components/bluetooth) |
| [bluetooth_adapters](https://www.home-assistant.io/components/bluetooth_adapters) |
| [brands](https://www.home-assistant.io/components/brands) |
| [broadlink](https://www.home-assistant.io/components/broadlink) |
| [broadlink.infrared](https://www.home-assistant.io/components/broadlink.infrared) |
| [broadlink.number](https://www.home-assistant.io/components/broadlink.number) |
| [broadlink.radio_frequency](https://www.home-assistant.io/components/broadlink.radio_frequency) |
| [broadlink.remote](https://www.home-assistant.io/components/broadlink.remote) |
| [broadlink.select](https://www.home-assistant.io/components/broadlink.select) |
| [broadlink.sensor](https://www.home-assistant.io/components/broadlink.sensor) |
| [broadlink.switch](https://www.home-assistant.io/components/broadlink.switch) |
| [browser_mod](https://www.home-assistant.io/components/browser_mod) |
| [browser_mod.binary_sensor](https://www.home-assistant.io/components/browser_mod.binary_sensor) |
| [browser_mod.camera](https://www.home-assistant.io/components/browser_mod.camera) |
| [browser_mod.light](https://www.home-assistant.io/components/browser_mod.light) |
| [browser_mod.media_player](https://www.home-assistant.io/components/browser_mod.media_player) |
| [browser_mod.sensor](https://www.home-assistant.io/components/browser_mod.sensor) |
| [bubble_card_tools](https://www.home-assistant.io/components/bubble_card_tools) |
| [bureau_of_meteorology](https://www.home-assistant.io/components/bureau_of_meteorology) |
| [bureau_of_meteorology.binary_sensor](https://www.home-assistant.io/components/bureau_of_meteorology.binary_sensor) |
| [bureau_of_meteorology.sensor](https://www.home-assistant.io/components/bureau_of_meteorology.sensor) |
| [bureau_of_meteorology.weather](https://www.home-assistant.io/components/bureau_of_meteorology.weather) |
| [button](https://www.home-assistant.io/components/button) |
| [calendar](https://www.home-assistant.io/components/calendar) |
| [camera](https://www.home-assistant.io/components/camera) |
| [cast](https://www.home-assistant.io/components/cast) |
| [cast.media_player](https://www.home-assistant.io/components/cast.media_player) |
| [cert_expiry](https://www.home-assistant.io/components/cert_expiry) |
| [cert_expiry.sensor](https://www.home-assistant.io/components/cert_expiry.sensor) |
| [climate](https://www.home-assistant.io/components/climate) |
| [cloud](https://www.home-assistant.io/components/cloud) |
| [cloud.binary_sensor](https://www.home-assistant.io/components/cloud.binary_sensor) |
| [cloud.stt](https://www.home-assistant.io/components/cloud.stt) |
| [cloud.tts](https://www.home-assistant.io/components/cloud.tts) |
| [cloudflare_tunnel_monitor](https://www.home-assistant.io/components/cloudflare_tunnel_monitor) |
| [cloudflare_tunnel_monitor.sensor](https://www.home-assistant.io/components/cloudflare_tunnel_monitor.sensor) |
| [cloudflare_tunnel_monitor.update](https://www.home-assistant.io/components/cloudflare_tunnel_monitor.update) |
| [co2signal](https://www.home-assistant.io/components/co2signal) |
| [co2signal.sensor](https://www.home-assistant.io/components/co2signal.sensor) |
| [command_line](https://www.home-assistant.io/components/command_line) |
| [command_line.binary_sensor](https://www.home-assistant.io/components/command_line.binary_sensor) |
| [command_line.sensor](https://www.home-assistant.io/components/command_line.sensor) |
| [config](https://www.home-assistant.io/components/config) |
| [conversation](https://www.home-assistant.io/components/conversation) |
| [counter](https://www.home-assistant.io/components/counter) |
| [cover](https://www.home-assistant.io/components/cover) |
| [cupertino](https://www.home-assistant.io/components/cupertino) |
| [custom_component_monitor](https://www.home-assistant.io/components/custom_component_monitor) |
| [custom_component_monitor.sensor](https://www.home-assistant.io/components/custom_component_monitor.sensor) |
| [custom_component_monitor.todo](https://www.home-assistant.io/components/custom_component_monitor.todo) |
| [custom_icons](https://www.home-assistant.io/components/custom_icons) |
| [daily](https://www.home-assistant.io/components/daily) |
| [daily.sensor](https://www.home-assistant.io/components/daily.sensor) |
| [date](https://www.home-assistant.io/components/date) |
| [datetime](https://www.home-assistant.io/components/datetime) |
| [dayoffpilot](https://www.home-assistant.io/components/dayoffpilot) |
| [dayoffpilot.calendar](https://www.home-assistant.io/components/dayoffpilot.calendar) |
| [default_config](https://www.home-assistant.io/components/default_config) |
| [derivative](https://www.home-assistant.io/components/derivative) |
| [derivative.sensor](https://www.home-assistant.io/components/derivative.sensor) |
| [device_automation](https://www.home-assistant.io/components/device_automation) |
| [device_tracker](https://www.home-assistant.io/components/device_tracker) |
| [dhcp](https://www.home-assistant.io/components/dhcp) |
| [diagnostics](https://www.home-assistant.io/components/diagnostics) |
| [doomsday_clock](https://www.home-assistant.io/components/doomsday_clock) |
| [doomsday_clock.sensor](https://www.home-assistant.io/components/doomsday_clock.sensor) |
| [door](https://www.home-assistant.io/components/door) |
| [dyson_local](https://www.home-assistant.io/components/dyson_local) |
| [dyson_local.binary_sensor](https://www.home-assistant.io/components/dyson_local.binary_sensor) |
| [dyson_local.button](https://www.home-assistant.io/components/dyson_local.button) |
| [dyson_local.climate](https://www.home-assistant.io/components/dyson_local.climate) |
| [dyson_local.fan](https://www.home-assistant.io/components/dyson_local.fan) |
| [dyson_local.select](https://www.home-assistant.io/components/dyson_local.select) |
| [dyson_local.sensor](https://www.home-assistant.io/components/dyson_local.sensor) |
| [dyson_local.switch](https://www.home-assistant.io/components/dyson_local.switch) |
| [emergencyapi](https://www.home-assistant.io/components/emergencyapi) |
| [emergencyapi.binary_sensor](https://www.home-assistant.io/components/emergencyapi.binary_sensor) |
| [emergencyapi.geo_location](https://www.home-assistant.io/components/emergencyapi.geo_location) |
| [emergencyapi.sensor](https://www.home-assistant.io/components/emergencyapi.sensor) |
| [energy](https://www.home-assistant.io/components/energy) |
| [energy.sensor](https://www.home-assistant.io/components/energy.sensor) |
| [esphome](https://www.home-assistant.io/components/esphome) |
| [esphome.button](https://www.home-assistant.io/components/esphome.button) |
| [esphome.sensor](https://www.home-assistant.io/components/esphome.sensor) |
| [esphome.switch](https://www.home-assistant.io/components/esphome.switch) |
| [esphome.update](https://www.home-assistant.io/components/esphome.update) |
| [event](https://www.home-assistant.io/components/event) |
| [fan](https://www.home-assistant.io/components/fan) |
| [feedparser](https://www.home-assistant.io/components/feedparser) |
| [feedparser.sensor](https://www.home-assistant.io/components/feedparser.sensor) |
| [ffmpeg](https://www.home-assistant.io/components/ffmpeg) |
| [file](https://www.home-assistant.io/components/file) |
| [file.notify](https://www.home-assistant.io/components/file.notify) |
| [file_upload](https://www.home-assistant.io/components/file_upload) |
| [filter](https://www.home-assistant.io/components/filter) |
| [filter.sensor](https://www.home-assistant.io/components/filter.sensor) |
| [flightradar24](https://www.home-assistant.io/components/flightradar24) |
| [flightradar24.button](https://www.home-assistant.io/components/flightradar24.button) |
| [flightradar24.device_tracker](https://www.home-assistant.io/components/flightradar24.device_tracker) |
| [flightradar24.sensor](https://www.home-assistant.io/components/flightradar24.sensor) |
| [flightradar24.switch](https://www.home-assistant.io/components/flightradar24.switch) |
| [flightradar24.text](https://www.home-assistant.io/components/flightradar24.text) |
| [folder](https://www.home-assistant.io/components/folder) |
| [folder.sensor](https://www.home-assistant.io/components/folder.sensor) |
| [forecast_solar](https://www.home-assistant.io/components/forecast_solar) |
| [forecast_solar.sensor](https://www.home-assistant.io/components/forecast_solar.sensor) |
| [frontend](https://www.home-assistant.io/components/frontend) |
| [fuel_prices](https://www.home-assistant.io/components/fuel_prices) |
| [fuel_prices.sensor](https://www.home-assistant.io/components/fuel_prices.sensor) |
| [garage_door](https://www.home-assistant.io/components/garage_door) |
| [gate](https://www.home-assistant.io/components/gate) |
| [gdacs](https://www.home-assistant.io/components/gdacs) |
| [gdacs.geo_location](https://www.home-assistant.io/components/gdacs.geo_location) |
| [gdacs.sensor](https://www.home-assistant.io/components/gdacs.sensor) |
| [geo_location](https://www.home-assistant.io/components/geo_location) |
| [go2rtc](https://www.home-assistant.io/components/go2rtc) |
| [goodwe](https://www.home-assistant.io/components/goodwe) |
| [goodwe.button](https://www.home-assistant.io/components/goodwe.button) |
| [goodwe.number](https://www.home-assistant.io/components/goodwe.number) |
| [goodwe.select](https://www.home-assistant.io/components/goodwe.select) |
| [goodwe.sensor](https://www.home-assistant.io/components/goodwe.sensor) |
| [goodwe.switch](https://www.home-assistant.io/components/goodwe.switch) |
| [google_drive](https://www.home-assistant.io/components/google_drive) |
| [google_drive.sensor](https://www.home-assistant.io/components/google_drive.sensor) |
| [google_home](https://www.home-assistant.io/components/google_home) |
| [google_home.binary_sensor](https://www.home-assistant.io/components/google_home.binary_sensor) |
| [google_home.button](https://www.home-assistant.io/components/google_home.button) |
| [google_home.device_tracker](https://www.home-assistant.io/components/google_home.device_tracker) |
| [google_home.event](https://www.home-assistant.io/components/google_home.event) |
| [google_home.number](https://www.home-assistant.io/components/google_home.number) |
| [google_home.sensor](https://www.home-assistant.io/components/google_home.sensor) |
| [google_home.switch](https://www.home-assistant.io/components/google_home.switch) |
| [google_translate.tts](https://www.home-assistant.io/components/google_translate.tts) |
| [group](https://www.home-assistant.io/components/group) |
| [group.light](https://www.home-assistant.io/components/group.light) |
| [group.notify](https://www.home-assistant.io/components/group.notify) |
| [ha_bom_australia](https://www.home-assistant.io/components/ha_bom_australia) |
| [ha_bom_australia.binary_sensor](https://www.home-assistant.io/components/ha_bom_australia.binary_sensor) |
| [ha_bom_australia.sensor](https://www.home-assistant.io/components/ha_bom_australia.sensor) |
| [ha_bom_australia.weather](https://www.home-assistant.io/components/ha_bom_australia.weather) |
| [ha_transportnsw](https://www.home-assistant.io/components/ha_transportnsw) |
| [ha_transportnsw.device_tracker](https://www.home-assistant.io/components/ha_transportnsw.device_tracker) |
| [ha_transportnsw.sensor](https://www.home-assistant.io/components/ha_transportnsw.sensor) |
| [hardware](https://www.home-assistant.io/components/hardware) |
| [hass_dyson](https://www.home-assistant.io/components/hass_dyson) |
| [hass_dyson.binary_sensor](https://www.home-assistant.io/components/hass_dyson.binary_sensor) |
| [hass_dyson.button](https://www.home-assistant.io/components/hass_dyson.button) |
| [hass_dyson.calendar](https://www.home-assistant.io/components/hass_dyson.calendar) |
| [hass_dyson.climate](https://www.home-assistant.io/components/hass_dyson.climate) |
| [hass_dyson.fan](https://www.home-assistant.io/components/hass_dyson.fan) |
| [hass_dyson.number](https://www.home-assistant.io/components/hass_dyson.number) |
| [hass_dyson.select](https://www.home-assistant.io/components/hass_dyson.select) |
| [hass_dyson.sensor](https://www.home-assistant.io/components/hass_dyson.sensor) |
| [hass_dyson.switch](https://www.home-assistant.io/components/hass_dyson.switch) |
| [hass_dyson.update](https://www.home-assistant.io/components/hass_dyson.update) |
| [hassio](https://www.home-assistant.io/components/hassio) |
| [hassio.binary_sensor](https://www.home-assistant.io/components/hassio.binary_sensor) |
| [hassio.sensor](https://www.home-assistant.io/components/hassio.sensor) |
| [hassio.switch](https://www.home-assistant.io/components/hassio.switch) |
| [hassio.update](https://www.home-assistant.io/components/hassio.update) |
| [haveibeenpwned.sensor](https://www.home-assistant.io/components/haveibeenpwned.sensor) |
| [hazardwatch](https://www.home-assistant.io/components/hazardwatch) |
| [hazardwatch.sensor](https://www.home-assistant.io/components/hazardwatch.sensor) |
| [hdhomerun](https://www.home-assistant.io/components/hdhomerun) |
| [hdhomerun.binary_sensor](https://www.home-assistant.io/components/hdhomerun.binary_sensor) |
| [hdhomerun.button](https://www.home-assistant.io/components/hdhomerun.button) |
| [hdhomerun.select](https://www.home-assistant.io/components/hdhomerun.select) |
| [hdhomerun.sensor](https://www.home-assistant.io/components/hdhomerun.sensor) |
| [hdhomerun.update](https://www.home-assistant.io/components/hdhomerun.update) |
| [health_bridge](https://www.home-assistant.io/components/health_bridge) |
| [health_bridge.device_tracker](https://www.home-assistant.io/components/health_bridge.device_tracker) |
| [health_bridge.sensor](https://www.home-assistant.io/components/health_bridge.sensor) |
| [health_coach](https://www.home-assistant.io/components/health_coach) |
| [health_coach.sensor](https://www.home-assistant.io/components/health_coach.sensor) |
| [here_travel_time](https://www.home-assistant.io/components/here_travel_time) |
| [here_travel_time.sensor](https://www.home-assistant.io/components/here_travel_time.sensor) |
| [history](https://www.home-assistant.io/components/history) |
| [history_stats](https://www.home-assistant.io/components/history_stats) |
| [history_stats.sensor](https://www.home-assistant.io/components/history_stats.sensor) |
| [holiday](https://www.home-assistant.io/components/holiday) |
| [holiday.calendar](https://www.home-assistant.io/components/holiday.calendar) |
| [holidays](https://www.home-assistant.io/components/holidays) |
| [holidays.calendar](https://www.home-assistant.io/components/holidays.calendar) |
| [homeassistant](https://www.home-assistant.io/components/homeassistant) |
| [homeassistant.scene](https://www.home-assistant.io/components/homeassistant.scene) |
| [homeassistant_alerts](https://www.home-assistant.io/components/homeassistant_alerts) |
| [homeassistant_hardware](https://www.home-assistant.io/components/homeassistant_hardware) |
| [homeassistant_sky_connect](https://www.home-assistant.io/components/homeassistant_sky_connect) |
| [homeassistant_sky_connect.switch](https://www.home-assistant.io/components/homeassistant_sky_connect.switch) |
| [homeassistant_sky_connect.update](https://www.home-assistant.io/components/homeassistant_sky_connect.update) |
| [homekit](https://www.home-assistant.io/components/homekit) |
| [http](https://www.home-assistant.io/components/http) |
| [humidifier](https://www.home-assistant.io/components/humidifier) |
| [humidity](https://www.home-assistant.io/components/humidity) |
| [ics_calendar](https://www.home-assistant.io/components/ics_calendar) |
| [ics_calendar.calendar](https://www.home-assistant.io/components/ics_calendar.calendar) |
| [illuminance](https://www.home-assistant.io/components/illuminance) |
| [image](https://www.home-assistant.io/components/image) |
| [image_processing](https://www.home-assistant.io/components/image_processing) |
| [image_upload](https://www.home-assistant.io/components/image_upload) |
| [influxdb](https://www.home-assistant.io/components/influxdb) |
| [infrared](https://www.home-assistant.io/components/infrared) |
| [input_boolean](https://www.home-assistant.io/components/input_boolean) |
| [input_button](https://www.home-assistant.io/components/input_button) |
| [input_datetime](https://www.home-assistant.io/components/input_datetime) |
| [input_number](https://www.home-assistant.io/components/input_number) |
| [input_select](https://www.home-assistant.io/components/input_select) |
| [input_text](https://www.home-assistant.io/components/input_text) |
| [integration](https://www.home-assistant.io/components/integration) |
| [integration.sensor](https://www.home-assistant.io/components/integration.sensor) |
| [intent](https://www.home-assistant.io/components/intent) |
| [ios](https://www.home-assistant.io/components/ios) |
| [ios.notify](https://www.home-assistant.io/components/ios.notify) |
| [ios.sensor](https://www.home-assistant.io/components/ios.sensor) |
| [kiosker](https://www.home-assistant.io/components/kiosker) |
| [kiosker.binary_sensor](https://www.home-assistant.io/components/kiosker.binary_sensor) |
| [kiosker.button](https://www.home-assistant.io/components/kiosker.button) |
| [kiosker.sensor](https://www.home-assistant.io/components/kiosker.sensor) |
| [kiosker.switch](https://www.home-assistant.io/components/kiosker.switch) |
| [labs](https://www.home-assistant.io/components/labs) |
| [lawn_mower](https://www.home-assistant.io/components/lawn_mower) |
| [lg_thinq](https://www.home-assistant.io/components/lg_thinq) |
| [lg_thinq.binary_sensor](https://www.home-assistant.io/components/lg_thinq.binary_sensor) |
| [lg_thinq.climate](https://www.home-assistant.io/components/lg_thinq.climate) |
| [lg_thinq.event](https://www.home-assistant.io/components/lg_thinq.event) |
| [lg_thinq.fan](https://www.home-assistant.io/components/lg_thinq.fan) |
| [lg_thinq.humidifier](https://www.home-assistant.io/components/lg_thinq.humidifier) |
| [lg_thinq.number](https://www.home-assistant.io/components/lg_thinq.number) |
| [lg_thinq.select](https://www.home-assistant.io/components/lg_thinq.select) |
| [lg_thinq.sensor](https://www.home-assistant.io/components/lg_thinq.sensor) |
| [lg_thinq.switch](https://www.home-assistant.io/components/lg_thinq.switch) |
| [lg_thinq.vacuum](https://www.home-assistant.io/components/lg_thinq.vacuum) |
| [lg_thinq.water_heater](https://www.home-assistant.io/components/lg_thinq.water_heater) |
| [light](https://www.home-assistant.io/components/light) |
| [livetrafficnsw](https://www.home-assistant.io/components/livetrafficnsw) |
| [livetrafficnsw.sensor](https://www.home-assistant.io/components/livetrafficnsw.sensor) |
| [llm](https://www.home-assistant.io/components/llm) |
| [local_ip](https://www.home-assistant.io/components/local_ip) |
| [local_ip.sensor](https://www.home-assistant.io/components/local_ip.sensor) |
| [lock](https://www.home-assistant.io/components/lock) |
| [logbook](https://www.home-assistant.io/components/logbook) |
| [logger](https://www.home-assistant.io/components/logger) |
| [lovelace](https://www.home-assistant.io/components/lovelace) |
| [lunar_phase](https://www.home-assistant.io/components/lunar_phase) |
| [lunar_phase.sensor](https://www.home-assistant.io/components/lunar_phase.sensor) |
| [map_tiles](https://www.home-assistant.io/components/map_tiles) |
| [marketplace](https://www.home-assistant.io/components/marketplace) |
| [marketplace.switch](https://www.home-assistant.io/components/marketplace.switch) |
| [marketplace.update](https://www.home-assistant.io/components/marketplace.update) |
| [matter](https://www.home-assistant.io/components/matter) |
| [matter.binary_sensor](https://www.home-assistant.io/components/matter.binary_sensor) |
| [matter.button](https://www.home-assistant.io/components/matter.button) |
| [matter.camera](https://www.home-assistant.io/components/matter.camera) |
| [matter.climate](https://www.home-assistant.io/components/matter.climate) |
| [matter.cover](https://www.home-assistant.io/components/matter.cover) |
| [matter.event](https://www.home-assistant.io/components/matter.event) |
| [matter.fan](https://www.home-assistant.io/components/matter.fan) |
| [matter.light](https://www.home-assistant.io/components/matter.light) |
| [matter.lock](https://www.home-assistant.io/components/matter.lock) |
| [matter.notify](https://www.home-assistant.io/components/matter.notify) |
| [matter.number](https://www.home-assistant.io/components/matter.number) |
| [matter.select](https://www.home-assistant.io/components/matter.select) |
| [matter.sensor](https://www.home-assistant.io/components/matter.sensor) |
| [matter.siren](https://www.home-assistant.io/components/matter.siren) |
| [matter.switch](https://www.home-assistant.io/components/matter.switch) |
| [matter.update](https://www.home-assistant.io/components/matter.update) |
| [matter.vacuum](https://www.home-assistant.io/components/matter.vacuum) |
| [matter.valve](https://www.home-assistant.io/components/matter.valve) |
| [matter.water_heater](https://www.home-assistant.io/components/matter.water_heater) |
| [matter_time_sync](https://www.home-assistant.io/components/matter_time_sync) |
| [matter_time_sync.button](https://www.home-assistant.io/components/matter_time_sync.button) |
| [mcp](https://www.home-assistant.io/components/mcp) |
| [mcp_server](https://www.home-assistant.io/components/mcp_server) |
| [media_player](https://www.home-assistant.io/components/media_player) |
| [media_source](https://www.home-assistant.io/components/media_source) |
| [met](https://www.home-assistant.io/components/met) |
| [met.sensor](https://www.home-assistant.io/components/met.sensor) |
| [met.weather](https://www.home-assistant.io/components/met.weather) |
| [mobile_app](https://www.home-assistant.io/components/mobile_app) |
| [mobile_app.binary_sensor](https://www.home-assistant.io/components/mobile_app.binary_sensor) |
| [mobile_app.device_tracker](https://www.home-assistant.io/components/mobile_app.device_tracker) |
| [mobile_app.notify](https://www.home-assistant.io/components/mobile_app.notify) |
| [mobile_app.sensor](https://www.home-assistant.io/components/mobile_app.sensor) |
| [moisture](https://www.home-assistant.io/components/moisture) |
| [moon](https://www.home-assistant.io/components/moon) |
| [moon.sensor](https://www.home-assistant.io/components/moon.sensor) |
| [motion](https://www.home-assistant.io/components/motion) |
| [mqtt](https://www.home-assistant.io/components/mqtt) |
| [mqtt.binary_sensor](https://www.home-assistant.io/components/mqtt.binary_sensor) |
| [mqtt.button](https://www.home-assistant.io/components/mqtt.button) |
| [mqtt.light](https://www.home-assistant.io/components/mqtt.light) |
| [mqtt.number](https://www.home-assistant.io/components/mqtt.number) |
| [mqtt.select](https://www.home-assistant.io/components/mqtt.select) |
| [mqtt.sensor](https://www.home-assistant.io/components/mqtt.sensor) |
| [mqtt.switch](https://www.home-assistant.io/components/mqtt.switch) |
| [mqtt.text](https://www.home-assistant.io/components/mqtt.text) |
| [mqtt.update](https://www.home-assistant.io/components/mqtt.update) |
| [multiscrape](https://www.home-assistant.io/components/multiscrape) |
| [multiscrape.button](https://www.home-assistant.io/components/multiscrape.button) |
| [multiscrape.sensor](https://www.home-assistant.io/components/multiscrape.sensor) |
| [my](https://www.home-assistant.io/components/my) |
| [myjdownloader](https://www.home-assistant.io/components/myjdownloader) |
| [myjdownloader.binary_sensor](https://www.home-assistant.io/components/myjdownloader.binary_sensor) |
| [myjdownloader.button](https://www.home-assistant.io/components/myjdownloader.button) |
| [myjdownloader.sensor](https://www.home-assistant.io/components/myjdownloader.sensor) |
| [myjdownloader.switch](https://www.home-assistant.io/components/myjdownloader.switch) |
| [myjdownloader.update](https://www.home-assistant.io/components/myjdownloader.update) |
| [nem_pd7day](https://www.home-assistant.io/components/nem_pd7day) |
| [nem_pd7day.sensor](https://www.home-assistant.io/components/nem_pd7day.sensor) |
| [network](https://www.home-assistant.io/components/network) |
| [notify](https://www.home-assistant.io/components/notify) |
| [nsw_rural_fire_service_feed.geo_location](https://www.home-assistant.io/components/nsw_rural_fire_service_feed.geo_location) |
| [nsw_rural_fire_service_fire_danger](https://www.home-assistant.io/components/nsw_rural_fire_service_fire_danger) |
| [nsw_rural_fire_service_fire_danger.binary_sensor](https://www.home-assistant.io/components/nsw_rural_fire_service_fire_danger.binary_sensor) |
| [nsw_rural_fire_service_fire_danger.sensor](https://www.home-assistant.io/components/nsw_rural_fire_service_fire_danger.sensor) |
| [nsw_tas_fuel_station](https://www.home-assistant.io/components/nsw_tas_fuel_station) |
| [nsw_tas_fuel_station.sensor](https://www.home-assistant.io/components/nsw_tas_fuel_station.sensor) |
| [number](https://www.home-assistant.io/components/number) |
| [occupancy](https://www.home-assistant.io/components/occupancy) |
| [oec_tariff_au](https://www.home-assistant.io/components/oec_tariff_au) |
| [oec_tariff_au.sensor](https://www.home-assistant.io/components/oec_tariff_au.sensor) |
| [onboarding](https://www.home-assistant.io/components/onboarding) |
| [opennem](https://www.home-assistant.io/components/opennem) |
| [opennem.sensor](https://www.home-assistant.io/components/opennem.sensor) |
| [openuv](https://www.home-assistant.io/components/openuv) |
| [openuv.binary_sensor](https://www.home-assistant.io/components/openuv.binary_sensor) |
| [openuv.sensor](https://www.home-assistant.io/components/openuv.sensor) |
| [openweathermap](https://www.home-assistant.io/components/openweathermap) |
| [openweathermap.sensor](https://www.home-assistant.io/components/openweathermap.sensor) |
| [openweathermap.weather](https://www.home-assistant.io/components/openweathermap.weather) |
| [orphan_cleaner](https://www.home-assistant.io/components/orphan_cleaner) |
| [otbr](https://www.home-assistant.io/components/otbr) |
| [panel_custom](https://www.home-assistant.io/components/panel_custom) |
| [persistent_notification](https://www.home-assistant.io/components/persistent_notification) |
| [person](https://www.home-assistant.io/components/person) |
| [personal_health_history.sensor](https://www.home-assistant.io/components/personal_health_history.sensor) |
| [ping](https://www.home-assistant.io/components/ping) |
| [ping.binary_sensor](https://www.home-assistant.io/components/ping.binary_sensor) |
| [ping.device_tracker](https://www.home-assistant.io/components/ping.device_tracker) |
| [ping.sensor](https://www.home-assistant.io/components/ping.sensor) |
| [pirateweather](https://www.home-assistant.io/components/pirateweather) |
| [pirateweather.sensor](https://www.home-assistant.io/components/pirateweather.sensor) |
| [pirateweather.weather](https://www.home-assistant.io/components/pirateweather.weather) |
| [plex](https://www.home-assistant.io/components/plex) |
| [plex.button](https://www.home-assistant.io/components/plex.button) |
| [plex.media_player](https://www.home-assistant.io/components/plex.media_player) |
| [plex.sensor](https://www.home-assistant.io/components/plex.sensor) |
| [plex.update](https://www.home-assistant.io/components/plex.update) |
| [power](https://www.home-assistant.io/components/power) |
| [profiler](https://www.home-assistant.io/components/profiler) |
| [proximity](https://www.home-assistant.io/components/proximity) |
| [proximity.sensor](https://www.home-assistant.io/components/proximity.sensor) |
| [proxmoxve_custom](https://www.home-assistant.io/components/proxmoxve_custom) |
| [proxmoxve_custom.binary_sensor](https://www.home-assistant.io/components/proxmoxve_custom.binary_sensor) |
| [proxmoxve_custom.button](https://www.home-assistant.io/components/proxmoxve_custom.button) |
| [proxmoxve_custom.sensor](https://www.home-assistant.io/components/proxmoxve_custom.sensor) |
| [proxmoxve_custom.update](https://www.home-assistant.io/components/proxmoxve_custom.update) |
| [pyscript](https://www.home-assistant.io/components/pyscript) |
| [python_script](https://www.home-assistant.io/components/python_script) |
| [qbittorrent](https://www.home-assistant.io/components/qbittorrent) |
| [qbittorrent.sensor](https://www.home-assistant.io/components/qbittorrent.sensor) |
| [qbittorrent.switch](https://www.home-assistant.io/components/qbittorrent.switch) |
| [radio_frequency](https://www.home-assistant.io/components/radio_frequency) |
| [rainfall_ifd](https://www.home-assistant.io/components/rainfall_ifd) |
| [rainfall_ifd.sensor](https://www.home-assistant.io/components/rainfall_ifd.sensor) |
| [readme](https://www.home-assistant.io/components/readme) |
| [recorder](https://www.home-assistant.io/components/recorder) |
| [remote](https://www.home-assistant.io/components/remote) |
| [remote_calendar](https://www.home-assistant.io/components/remote_calendar) |
| [remote_calendar.calendar](https://www.home-assistant.io/components/remote_calendar.calendar) |
| [repairs](https://www.home-assistant.io/components/repairs) |
| [rest](https://www.home-assistant.io/components/rest) |
| [rest.sensor](https://www.home-assistant.io/components/rest.sensor) |
| [sabnzbd](https://www.home-assistant.io/components/sabnzbd) |
| [sabnzbd.binary_sensor](https://www.home-assistant.io/components/sabnzbd.binary_sensor) |
| [sabnzbd.button](https://www.home-assistant.io/components/sabnzbd.button) |
| [sabnzbd.number](https://www.home-assistant.io/components/sabnzbd.number) |
| [sabnzbd.sensor](https://www.home-assistant.io/components/sabnzbd.sensor) |
| [satellitetracker](https://www.home-assistant.io/components/satellitetracker) |
| [satellitetracker.binary_sensor](https://www.home-assistant.io/components/satellitetracker.binary_sensor) |
| [satellitetracker.device_tracker](https://www.home-assistant.io/components/satellitetracker.device_tracker) |
| [satellitetracker.sensor](https://www.home-assistant.io/components/satellitetracker.sensor) |
| [scene](https://www.home-assistant.io/components/scene) |
| [schedule](https://www.home-assistant.io/components/schedule) |
| [script](https://www.home-assistant.io/components/script) |
| [search](https://www.home-assistant.io/components/search) |
| [season](https://www.home-assistant.io/components/season) |
| [season.sensor](https://www.home-assistant.io/components/season.sensor) |
| [select](https://www.home-assistant.io/components/select) |
| [sensibo](https://www.home-assistant.io/components/sensibo) |
| [sensibo.binary_sensor](https://www.home-assistant.io/components/sensibo.binary_sensor) |
| [sensibo.button](https://www.home-assistant.io/components/sensibo.button) |
| [sensibo.climate](https://www.home-assistant.io/components/sensibo.climate) |
| [sensibo.number](https://www.home-assistant.io/components/sensibo.number) |
| [sensibo.select](https://www.home-assistant.io/components/sensibo.select) |
| [sensibo.sensor](https://www.home-assistant.io/components/sensibo.sensor) |
| [sensibo.switch](https://www.home-assistant.io/components/sensibo.switch) |
| [sensibo.update](https://www.home-assistant.io/components/sensibo.update) |
| [sensor](https://www.home-assistant.io/components/sensor) |
| [shell_command](https://www.home-assistant.io/components/shell_command) |
| [siren](https://www.home-assistant.io/components/siren) |
| [slack](https://www.home-assistant.io/components/slack) |
| [slack.notify](https://www.home-assistant.io/components/slack.notify) |
| [slack.sensor](https://www.home-assistant.io/components/slack.sensor) |
| [smartthinq_sensors](https://www.home-assistant.io/components/smartthinq_sensors) |
| [smartthinq_sensors.binary_sensor](https://www.home-assistant.io/components/smartthinq_sensors.binary_sensor) |
| [smartthinq_sensors.button](https://www.home-assistant.io/components/smartthinq_sensors.button) |
| [smartthinq_sensors.climate](https://www.home-assistant.io/components/smartthinq_sensors.climate) |
| [smartthinq_sensors.fan](https://www.home-assistant.io/components/smartthinq_sensors.fan) |
| [smartthinq_sensors.humidifier](https://www.home-assistant.io/components/smartthinq_sensors.humidifier) |
| [smartthinq_sensors.light](https://www.home-assistant.io/components/smartthinq_sensors.light) |
| [smartthinq_sensors.number](https://www.home-assistant.io/components/smartthinq_sensors.number) |
| [smartthinq_sensors.select](https://www.home-assistant.io/components/smartthinq_sensors.select) |
| [smartthinq_sensors.sensor](https://www.home-assistant.io/components/smartthinq_sensors.sensor) |
| [smartthinq_sensors.switch](https://www.home-assistant.io/components/smartthinq_sensors.switch) |
| [smartthinq_sensors.water_heater](https://www.home-assistant.io/components/smartthinq_sensors.water_heater) |
| [solar_illuminance](https://www.home-assistant.io/components/solar_illuminance) |
| [solar_illuminance.sensor](https://www.home-assistant.io/components/solar_illuminance.sensor) |
| [solcast_solar](https://www.home-assistant.io/components/solcast_solar) |
| [solcast_solar.select](https://www.home-assistant.io/components/solcast_solar.select) |
| [solcast_solar.sensor](https://www.home-assistant.io/components/solcast_solar.sensor) |
| [solcast_solar_enhanced](https://www.home-assistant.io/components/solcast_solar_enhanced) |
| [solcast_solar_enhanced.sensor](https://www.home-assistant.io/components/solcast_solar_enhanced.sensor) |
| [solstice_season](https://www.home-assistant.io/components/solstice_season) |
| [solstice_season.sensor](https://www.home-assistant.io/components/solstice_season.sensor) |
| [sonos](https://www.home-assistant.io/components/sonos) |
| [sonos.binary_sensor](https://www.home-assistant.io/components/sonos.binary_sensor) |
| [sonos.button](https://www.home-assistant.io/components/sonos.button) |
| [sonos.media_player](https://www.home-assistant.io/components/sonos.media_player) |
| [sonos.number](https://www.home-assistant.io/components/sonos.number) |
| [sonos.select](https://www.home-assistant.io/components/sonos.select) |
| [sonos.sensor](https://www.home-assistant.io/components/sonos.sensor) |
| [sonos.switch](https://www.home-assistant.io/components/sonos.switch) |
| [speedtestdotnet](https://www.home-assistant.io/components/speedtestdotnet) |
| [speedtestdotnet.sensor](https://www.home-assistant.io/components/speedtestdotnet.sensor) |
| [spook](https://www.home-assistant.io/components/spook) |
| [spook.binary_sensor](https://www.home-assistant.io/components/spook.binary_sensor) |
| [spook.button](https://www.home-assistant.io/components/spook.button) |
| [spook.event](https://www.home-assistant.io/components/spook.event) |
| [spook.number](https://www.home-assistant.io/components/spook.number) |
| [spook.select](https://www.home-assistant.io/components/spook.select) |
| [spook.sensor](https://www.home-assistant.io/components/spook.sensor) |
| [spook.switch](https://www.home-assistant.io/components/spook.switch) |
| [spook.time](https://www.home-assistant.io/components/spook.time) |
| [spook.update](https://www.home-assistant.io/components/spook.update) |
| [sports_ticker](https://www.home-assistant.io/components/sports_ticker) |
| [sportsradar](https://www.home-assistant.io/components/sportsradar) |
| [sportsradar.sensor](https://www.home-assistant.io/components/sportsradar.sensor) |
| [spotify](https://www.home-assistant.io/components/spotify) |
| [spotify.media_player](https://www.home-assistant.io/components/spotify.media_player) |
| [sql](https://www.home-assistant.io/components/sql) |
| [sql.sensor](https://www.home-assistant.io/components/sql.sensor) |
| [ssdp](https://www.home-assistant.io/components/ssdp) |
| [starlink](https://www.home-assistant.io/components/starlink) |
| [starlink.binary_sensor](https://www.home-assistant.io/components/starlink.binary_sensor) |
| [starlink.button](https://www.home-assistant.io/components/starlink.button) |
| [starlink.device_tracker](https://www.home-assistant.io/components/starlink.device_tracker) |
| [starlink.sensor](https://www.home-assistant.io/components/starlink.sensor) |
| [starlink.switch](https://www.home-assistant.io/components/starlink.switch) |
| [starlink.time](https://www.home-assistant.io/components/starlink.time) |
| [start_time](https://www.home-assistant.io/components/start_time) |
| [start_time.sensor](https://www.home-assistant.io/components/start_time.sensor) |
| [statistics](https://www.home-assistant.io/components/statistics) |
| [statistics.sensor](https://www.home-assistant.io/components/statistics.sensor) |
| [storage_manager](https://www.home-assistant.io/components/storage_manager) |
| [storage_manager.binary_sensor](https://www.home-assistant.io/components/storage_manager.binary_sensor) |
| [storage_manager.button](https://www.home-assistant.io/components/storage_manager.button) |
| [storage_manager.sensor](https://www.home-assistant.io/components/storage_manager.sensor) |
| [stream](https://www.home-assistant.io/components/stream) |
| [stt](https://www.home-assistant.io/components/stt) |
| [sun](https://www.home-assistant.io/components/sun) |
| [sun.binary_sensor](https://www.home-assistant.io/components/sun.binary_sensor) |
| [sun.sensor](https://www.home-assistant.io/components/sun.sensor) |
| [sun2](https://www.home-assistant.io/components/sun2) |
| [sun2.binary_sensor](https://www.home-assistant.io/components/sun2.binary_sensor) |
| [sun2.sensor](https://www.home-assistant.io/components/sun2.sensor) |
| [swatch_time](https://www.home-assistant.io/components/swatch_time) |
| [swatch_time.sensor](https://www.home-assistant.io/components/swatch_time.sensor) |
| [switch](https://www.home-assistant.io/components/switch) |
| [synology_dsm](https://www.home-assistant.io/components/synology_dsm) |
| [synology_dsm.binary_sensor](https://www.home-assistant.io/components/synology_dsm.binary_sensor) |
| [synology_dsm.button](https://www.home-assistant.io/components/synology_dsm.button) |
| [synology_dsm.camera](https://www.home-assistant.io/components/synology_dsm.camera) |
| [synology_dsm.select](https://www.home-assistant.io/components/synology_dsm.select) |
| [synology_dsm.sensor](https://www.home-assistant.io/components/synology_dsm.sensor) |
| [synology_dsm.switch](https://www.home-assistant.io/components/synology_dsm.switch) |
| [synology_dsm.update](https://www.home-assistant.io/components/synology_dsm.update) |
| [syslog.notify](https://www.home-assistant.io/components/syslog.notify) |
| [system_health](https://www.home-assistant.io/components/system_health) |
| [system_log](https://www.home-assistant.io/components/system_log) |
| [systemmonitor](https://www.home-assistant.io/components/systemmonitor) |
| [systemmonitor.binary_sensor](https://www.home-assistant.io/components/systemmonitor.binary_sensor) |
| [systemmonitor.sensor](https://www.home-assistant.io/components/systemmonitor.sensor) |
| [tag](https://www.home-assistant.io/components/tag) |
| [tautulli](https://www.home-assistant.io/components/tautulli) |
| [tautulli.sensor](https://www.home-assistant.io/components/tautulli.sensor) |
| [teamtracker](https://www.home-assistant.io/components/teamtracker) |
| [teamtracker.sensor](https://www.home-assistant.io/components/teamtracker.sensor) |
| [temperature](https://www.home-assistant.io/components/temperature) |
| [template](https://www.home-assistant.io/components/template) |
| [template.binary_sensor](https://www.home-assistant.io/components/template.binary_sensor) |
| [template.fan](https://www.home-assistant.io/components/template.fan) |
| [template.select](https://www.home-assistant.io/components/template.select) |
| [template.sensor](https://www.home-assistant.io/components/template.sensor) |
| [template.switch](https://www.home-assistant.io/components/template.switch) |
| [template.weather](https://www.home-assistant.io/components/template.weather) |
| [text](https://www.home-assistant.io/components/text) |
| [thread](https://www.home-assistant.io/components/thread) |
| [time](https://www.home-assistant.io/components/time) |
| [time_date](https://www.home-assistant.io/components/time_date) |
| [time_date.sensor](https://www.home-assistant.io/components/time_date.sensor) |
| [timer](https://www.home-assistant.io/components/timer) |
| [timer_list](https://www.home-assistant.io/components/timer_list) |
| [tod](https://www.home-assistant.io/components/tod) |
| [tod.binary_sensor](https://www.home-assistant.io/components/tod.binary_sensor) |
| [todo](https://www.home-assistant.io/components/todo) |
| [trace](https://www.home-assistant.io/components/trace) |
| [trend.binary_sensor](https://www.home-assistant.io/components/trend.binary_sensor) |
| [tts](https://www.home-assistant.io/components/tts) |
| [unifi](https://www.home-assistant.io/components/unifi) |
| [unifi.button](https://www.home-assistant.io/components/unifi.button) |
| [unifi.date](https://www.home-assistant.io/components/unifi.date) |
| [unifi.device_tracker](https://www.home-assistant.io/components/unifi.device_tracker) |
| [unifi.image](https://www.home-assistant.io/components/unifi.image) |
| [unifi.light](https://www.home-assistant.io/components/unifi.light) |
| [unifi.select](https://www.home-assistant.io/components/unifi.select) |
| [unifi.sensor](https://www.home-assistant.io/components/unifi.sensor) |
| [unifi.switch](https://www.home-assistant.io/components/unifi.switch) |
| [unifi.time](https://www.home-assistant.io/components/unifi.time) |
| [unifi.update](https://www.home-assistant.io/components/unifi.update) |
| [unifi_discovery](https://www.home-assistant.io/components/unifi_discovery) |
| [unifi_insights](https://www.home-assistant.io/components/unifi_insights) |
| [unifi_insights.alarm_control_panel](https://www.home-assistant.io/components/unifi_insights.alarm_control_panel) |
| [unifi_insights.binary_sensor](https://www.home-assistant.io/components/unifi_insights.binary_sensor) |
| [unifi_insights.button](https://www.home-assistant.io/components/unifi_insights.button) |
| [unifi_insights.camera](https://www.home-assistant.io/components/unifi_insights.camera) |
| [unifi_insights.cover](https://www.home-assistant.io/components/unifi_insights.cover) |
| [unifi_insights.device_tracker](https://www.home-assistant.io/components/unifi_insights.device_tracker) |
| [unifi_insights.event](https://www.home-assistant.io/components/unifi_insights.event) |
| [unifi_insights.image](https://www.home-assistant.io/components/unifi_insights.image) |
| [unifi_insights.light](https://www.home-assistant.io/components/unifi_insights.light) |
| [unifi_insights.lock](https://www.home-assistant.io/components/unifi_insights.lock) |
| [unifi_insights.media_player](https://www.home-assistant.io/components/unifi_insights.media_player) |
| [unifi_insights.number](https://www.home-assistant.io/components/unifi_insights.number) |
| [unifi_insights.select](https://www.home-assistant.io/components/unifi_insights.select) |
| [unifi_insights.sensor](https://www.home-assistant.io/components/unifi_insights.sensor) |
| [unifi_insights.siren](https://www.home-assistant.io/components/unifi_insights.siren) |
| [unifi_insights.switch](https://www.home-assistant.io/components/unifi_insights.switch) |
| [unifi_insights.update](https://www.home-assistant.io/components/unifi_insights.update) |
| [unifi_wan](https://www.home-assistant.io/components/unifi_wan) |
| [unifi_wan.binary_sensor](https://www.home-assistant.io/components/unifi_wan.binary_sensor) |
| [unifi_wan.button](https://www.home-assistant.io/components/unifi_wan.button) |
| [unifi_wan.sensor](https://www.home-assistant.io/components/unifi_wan.sensor) |
| [unifi_wan.switch](https://www.home-assistant.io/components/unifi_wan.switch) |
| [universal.media_player](https://www.home-assistant.io/components/universal.media_player) |
| [untappd](https://www.home-assistant.io/components/untappd) |
| [untappd.sensor](https://www.home-assistant.io/components/untappd.sensor) |
| [update](https://www.home-assistant.io/components/update) |
| [uptime](https://www.home-assistant.io/components/uptime) |
| [uptime.sensor](https://www.home-assistant.io/components/uptime.sensor) |
| [uptime_kuma](https://www.home-assistant.io/components/uptime_kuma) |
| [uptime_kuma.sensor](https://www.home-assistant.io/components/uptime_kuma.sensor) |
| [uptime_kuma.update](https://www.home-assistant.io/components/uptime_kuma.update) |
| [usage_prediction](https://www.home-assistant.io/components/usage_prediction) |
| [usb](https://www.home-assistant.io/components/usb) |
| [usgs_earthquakes_feed.geo_location](https://www.home-assistant.io/components/usgs_earthquakes_feed.geo_location) |
| [utility_meter](https://www.home-assistant.io/components/utility_meter) |
| [utility_meter.select](https://www.home-assistant.io/components/utility_meter.select) |
| [utility_meter.sensor](https://www.home-assistant.io/components/utility_meter.sensor) |
| [vacuum](https://www.home-assistant.io/components/vacuum) |
| [valve](https://www.home-assistant.io/components/valve) |
| [version](https://www.home-assistant.io/components/version) |
| [version.binary_sensor](https://www.home-assistant.io/components/version.binary_sensor) |
| [version.sensor](https://www.home-assistant.io/components/version.sensor) |
| [vibration](https://www.home-assistant.io/components/vibration) |
| [voice_support](https://www.home-assistant.io/components/voice_support) |
| [wake_on_lan](https://www.home-assistant.io/components/wake_on_lan) |
| [wake_word](https://www.home-assistant.io/components/wake_word) |
| [waqi](https://www.home-assistant.io/components/waqi) |
| [waqi.sensor](https://www.home-assistant.io/components/waqi.sensor) |
| [waste_collection_schedule](https://www.home-assistant.io/components/waste_collection_schedule) |
| [waste_collection_schedule.calendar](https://www.home-assistant.io/components/waste_collection_schedule.calendar) |
| [waste_collection_schedule.sensor](https://www.home-assistant.io/components/waste_collection_schedule.sensor) |
| [water_heater](https://www.home-assistant.io/components/water_heater) |
| [waternsw](https://www.home-assistant.io/components/waternsw) |
| [waternsw.sensor](https://www.home-assistant.io/components/waternsw.sensor) |
| [weather](https://www.home-assistant.io/components/weather) |
| [weatherflow](https://www.home-assistant.io/components/weatherflow) |
| [weatherflow.event](https://www.home-assistant.io/components/weatherflow.event) |
| [weatherflow.sensor](https://www.home-assistant.io/components/weatherflow.sensor) |
| [weatherflow_cloud](https://www.home-assistant.io/components/weatherflow_cloud) |
| [weatherflow_cloud.sensor](https://www.home-assistant.io/components/weatherflow_cloud.sensor) |
| [weatherflow_cloud.weather](https://www.home-assistant.io/components/weatherflow_cloud.weather) |
| [weatherflow_forecast](https://www.home-assistant.io/components/weatherflow_forecast) |
| [weatherflow_forecast.binary_sensor](https://www.home-assistant.io/components/weatherflow_forecast.binary_sensor) |
| [weatherflow_forecast.sensor](https://www.home-assistant.io/components/weatherflow_forecast.sensor) |
| [weatherflow_forecast.weather](https://www.home-assistant.io/components/weatherflow_forecast.weather) |
| [web_rtc](https://www.home-assistant.io/components/web_rtc) |
| [webhook](https://www.home-assistant.io/components/webhook) |
| [webostv](https://www.home-assistant.io/components/webostv) |
| [webostv.media_player](https://www.home-assistant.io/components/webostv.media_player) |
| [webostv.notify](https://www.home-assistant.io/components/webostv.notify) |
| [webostv.switch](https://www.home-assistant.io/components/webostv.switch) |
| [websocket_api](https://www.home-assistant.io/components/websocket_api) |
| [whodunnit](https://www.home-assistant.io/components/whodunnit) |
| [whodunnit.sensor](https://www.home-assistant.io/components/whodunnit.sensor) |
| [whoop](https://www.home-assistant.io/components/whoop) |
| [whoop.sensor](https://www.home-assistant.io/components/whoop.sensor) |
| [willyweather](https://www.home-assistant.io/components/willyweather) |
| [willyweather.binary_sensor](https://www.home-assistant.io/components/willyweather.binary_sensor) |
| [willyweather.sensor](https://www.home-assistant.io/components/willyweather.sensor) |
| [willyweather.weather](https://www.home-assistant.io/components/willyweather.weather) |
| [window](https://www.home-assistant.io/components/window) |
| [withings](https://www.home-assistant.io/components/withings) |
| [withings.binary_sensor](https://www.home-assistant.io/components/withings.binary_sensor) |
| [withings.calendar](https://www.home-assistant.io/components/withings.calendar) |
| [withings.sensor](https://www.home-assistant.io/components/withings.sensor) |
| [workday](https://www.home-assistant.io/components/workday) |
| [workday.binary_sensor](https://www.home-assistant.io/components/workday.binary_sensor) |
| [workday.calendar](https://www.home-assistant.io/components/workday.calendar) |
| [worldclock](https://www.home-assistant.io/components/worldclock) |
| [worldclock.sensor](https://www.home-assistant.io/components/worldclock.sensor) |
| [worlds_air_quality_index](https://www.home-assistant.io/components/worlds_air_quality_index) |
| [worlds_air_quality_index.sensor](https://www.home-assistant.io/components/worlds_air_quality_index.sensor) |
| [ws_core](https://www.home-assistant.io/components/ws_core) |
| [ws_core.binary_sensor](https://www.home-assistant.io/components/ws_core.binary_sensor) |
| [ws_core.event](https://www.home-assistant.io/components/ws_core.event) |
| [ws_core.number](https://www.home-assistant.io/components/ws_core.number) |
| [ws_core.select](https://www.home-assistant.io/components/ws_core.select) |
| [ws_core.sensor](https://www.home-assistant.io/components/ws_core.sensor) |
| [ws_core.switch](https://www.home-assistant.io/components/ws_core.switch) |
| [ws_core.weather](https://www.home-assistant.io/components/ws_core.weather) |
| [yahoofinance](https://www.home-assistant.io/components/yahoofinance) |
| [yahoofinance.sensor](https://www.home-assistant.io/components/yahoofinance.sensor) |
| [your_spotify](https://www.home-assistant.io/components/your_spotify) |
| [your_spotify.binary_sensor](https://www.home-assistant.io/components/your_spotify.binary_sensor) |
| [your_spotify.button](https://www.home-assistant.io/components/your_spotify.button) |
| [your_spotify.sensor](https://www.home-assistant.io/components/your_spotify.sensor) |
| [zeroconf](https://www.home-assistant.io/components/zeroconf) |
| [zodiac](https://www.home-assistant.io/components/zodiac) |
| [zodiac.sensor](https://www.home-assistant.io/components/zodiac.sensor) |
| [zone](https://www.home-assistant.io/components/zone) |
</details>

<details><summary>0 Custom Integrations</summary>

| Name | Version | Description | Authors |
| --- | --- | --- | --- |
</details>

<details><summary>0 Lovelace Plugins</summary>

| Name | Version | Description |
| --- | --- | --- |<details><summary>0 Themes</summary>

| Name | Version | Description |
| --- | --- | --- |

<details><summary>22 Addons via HA Operating System</summary>

| Name | Version | Description | Repository |
| --- | --- | --- | --- |
| ADS-B Monitor | 1.19.3 | Your PiAware / dump1090-fa receiver as a dashboard (map, flights, coverage, 3D cockpit with HUD) and phone alerts. | 1efdaa99 |
| Advanced SSH & Web Terminal | 24.2.1 | A supercharged SSH & Web Terminal access to your Home Assistant instance | a0d7b954 |
| chrony | 6.1.0 | A local NTP (Network Time Protocol) server for cameras etc. | a0d7b954 |
| Cloudflared | 7.2.0 | Use a Cloudflare Tunnel to remotely connect to Home Assistant without opening any ports | 9074a9fa |
| DbStats | 0.5.12 | Database stats for Home Assistant | 8bce8ef4 |
| ESPHome Device Builder | 2026.12.2 | Build your own smart home devices using ESPHome, no programming experience required | 15ef4d2f |
| eufy-security-ws | 3.1.0 | Allows you to control Eufy security devices over websocket by connecting to the Eufy cloud servers and local/remote stations | 402f1039 |
| Glances | 0.23.2 | A cross-platform system monitoring tool | a0d7b954 |
| JupyterLab | 0.18.3 | Create documents containing live code, equations, visualizations, and explanatory text | a0d7b954 |
| MariaDB | 4.0.0 | A SQL database server | core |
| Matter Server | 9.4.0 | Matter WebSocket Server for Home Assistant Matter support. | core |
| Music Assistant | 2.11.3 | The Music Assistant server is a free, opensource Media library manager that connects to your streaming services and a wide range of connected speakers. | d5369777 |
| Node-RED | 22.2.2 | Flow-based programming for the Internet of Things | a0d7b954 |
| OpenThread Border Router | 3.5.0 | OpenThread Border Router app | core |
| OTADeck | 1.0.2 | Watch live TV from your HDHomeRun in any browser, as many channels at once as you have tuners, with a program guide | 3f6e2cf8 |
| phpMyAdmin | 0.14.1 | A web interface for the official MariaDB app | a0d7b954 |
| Samba share | 12.11.0 | Expose Home Assistant folders with SMB/CIFS | core |
| Silicon Labs Multiprotocol [deprecated] | 2.4.6 | Zigbee and OpenThread multiprotocol add-on | core |
| Zigbee Studio | 0.8.5 | A fast, live web UI for Zigbee2MQTT, beside its own: devices by floor and room, every setting a device has, groups, pairing, firmware, the live log and network health, with the Zigbee Sniffer's signal and traffic history, routes, incidents, live frames, the mesh map and floor plans with coverage; Zigbee2MQTT's settings, restart, backup, Touchlink and a dev console; and a network adapter's (Stick Bridge's) health and traffic. Read-only until you allow control. | 50544c32 |
| Zigbee2MQTT | 2.14.4-1 | Use your ZigBee devices without the vendor's bridge or gateway | 45df7312 |
| ZigStar Silicon Labs FW Flasher | 0.1.5 | ZigStar Silicon Labs firmware flasher add-on | 193f5383 |
| ZigStar TI CC2652P/P7 FW Flasher | 0.8.1 | ZigStar TI CC2652P/P7 firmware flasher add-on | 193f5383 |
</details>


| [Menu](#menu) |

---

## Screenshots

![Screenshot - Home](./.assets/home.png?raw=True){: width="30%"}
![Screenshot - Devices](./.assets/devices.png?raw=True){: width="30%"}
![Screenshot - Home Assistant](./.assets/homeassistant.png?raw=True){: width="30%"}
![Screenshot - Sports](./.assets/sports.png?raw=True){: width="30%"}
![Screenshot - Solar](./.assets/solar.png?raw=True){: width="30%"}
![Screenshot - Untappd](./.assets/untappd.png?raw=True){: width="30%"}
![Screenshot - Weather](./.assets/weather.png?raw=True){: width="30%"}

| [Menu](#menu) |

---

## Licence

This is free and unencumbered software released into the public domain.

Anyone is free to copy, modify, publish, use, compile, sell, or distribute this software, either in source code form or as a compiled binary, for any purpose, commercial or non-commercial, and by any means.

In jurisdictions that recognize copyright laws, the author or authors of this software dedicate any and all copyright interest in the software to the public domain. We make this dedication for the benefit of the public at large and to the detriment of our heirs and successors. We intend this dedication to be an overt act of relinquishment in perpetuity of all present and future rights to this software under copyright law.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE AUTHORS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM, OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE SOFTWARE.

For more information, please refer to [https://unlicense.org](https://unlicense.org)

| [Menu](#menu) |

---

Generated by the [custom readme integration](https://github.com/custom-components/readme)

[buymeacoffee-shield]: https://www.buymeacoffee.com/assets/img/guidelines/download-assets-sm-2.svg
[buymeacoffee]: https://www.buymeacoffee.com/bacco007

[home-assistant]: https://home-assistant.io

[ha-version]: https://www.home-assistant.io/blog/categories/release-notes/
[ha-version-shield]: https://img.shields.io/badge/2027.1.0b0-555555?style=flat-square&logo=home-assistant

[github-build-status-shield]: https://img.shields.io/github/actions/workflow/status/bacco007/HomeAssistantConfig/homeassistant.yaml?branch=master&style=flat-square&logo=github-actions&logoColor=838B95
[github-build-status]: https://github.com/bacco007/HomeAssistantConfig/actions/workflows/homeassistant.yaml

[github-last-commit]: https://img.shields.io/github/last-commit/bacco007/HomeAssistantConfig/master?style=flat-square&logo=github&logoColor=838B95
[github-master]: https://github.com/bacco007/HomeAssistantConfig/commits/master

[commits-shield]: https://img.shields.io/github/commit-activity/m/bacco007/HomeAssistantConfig/master?style=flat-square&logo=github&logoColor=838B95
[commits]: https://github.com/bacco007/HomeAssistantConfig/commits/master

[forum-shield]: https://img.shields.io/discourse/topics?style=flat-square&label=community&logo=discourse&color=46B4ED&logoColor=46B4ED&server=https%3A%2F%2Fcommunity.home-assistant.io
[forum]: https://community.home-assistant.io

[discord-shield]: https://img.shields.io/discord/330944238910963714?style=flat-square&color=7289da&label=discord&logo=discord
[discord]: https://discord.gg/c5DvZ4e

[automations]: https://github.com/bacco007/HomeAssistantConfig/blob/master/automations.yaml
[integrations]: https://github.com/bacco007/HomeAssistantConfig/tree/master/integrations

[github-stars-shield]: https://img.shields.io/github/stars/bacco007/HomeAssistantConfig.svg?style=plasticr
[github-stars]: https://github.com/bacco007/HomeAssistantConfig/stargazers

[licence-shield]: https://img.shields.io/badge/license-Unlicense-blue.svg?style=flat-square

[social-twitter-shield]: https://img.shields.io/twitter/follow/bacco007?style=social
[social-twitter]: https://www.x.com/bacco007
[social-mastodon-shield]: https://img.shields.io/mastodon/follow/000451950?domain=https%3A%2F%2Fmastodon.social
[social-mastodon]: https://mastodon.social/bacco007
[ha-community-shield]: https://img.shields.io/badge/HA%20community-forum-orange
[ha-community]: https://community.home-assistant.io/u/bacco007/summary