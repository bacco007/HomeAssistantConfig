"""Service schemas for Armadarr."""

import probatio
from homeassistant.helpers import config_validation as cv

SCHEMA_BASE = probatio.Schema({probatio.Required("entry_id"): cv.string})
SCHEMA_SYSTEM_TASK = SCHEMA_BASE.extend({probatio.Required("task"): cv.string})
SCHEMA_DELETE_QUEUE_ITEM = SCHEMA_BASE.extend(
    {
        probatio.Required("item_id"): cv.positive_int,
        probatio.Optional("remove_from_client"): cv.boolean,
        probatio.Optional("blocklist"): cv.boolean,
        probatio.Optional("skip_redownload"): cv.boolean,
    }
)
SCHEMA_LOOKUP = SCHEMA_BASE.extend({probatio.Required("term"): cv.string})
SCHEMA_SEARCH_ITEM = SCHEMA_BASE.extend({probatio.Required("item_id"): cv.positive_int})
SCHEMA_ADD_BASE = SCHEMA_BASE.extend(
    {
        probatio.Required("quality_profile_id"): cv.positive_int,
        probatio.Required("root_folder_path"): cv.string,
        probatio.Optional("monitored"): cv.boolean,
        probatio.Optional("search_for_missing"): cv.boolean,
    }
)
SCHEMA_ADD_SERIES = SCHEMA_ADD_BASE.extend(
    {
        probatio.Optional("title"): cv.string,
        probatio.Optional("tvdb_id"): cv.positive_int,
    }
)
SCHEMA_ADD_MOVIE = SCHEMA_ADD_BASE.extend(
    {
        probatio.Optional("title"): cv.string,
        probatio.Optional("tmdb_id"): cv.positive_int,
    }
)
SCHEMA_ADD_ARTIST_AUTHOR_BASE = SCHEMA_ADD_BASE.extend(
    {
        probatio.Optional("name"): cv.string,
        probatio.Required("metadata_profile_id"): cv.positive_int,
    }
)
SCHEMA_ADD_ARTIST = SCHEMA_ADD_ARTIST_AUTHOR_BASE.extend(
    {probatio.Optional("mb_id"): cv.string}
)
SCHEMA_ADD_AUTHOR = SCHEMA_ADD_ARTIST_AUTHOR_BASE.extend(
    {probatio.Optional("author_id"): cv.string}
)
SCHEMA_DISPATCHARR_REFRESH_M3U = SCHEMA_BASE.extend(
    {
        probatio.Optional("data"): dict,
    }
)
SCHEMA_DISPATCHARR_REFRESH_EPG = SCHEMA_BASE.extend(
    {
        probatio.Optional("data"): dict,
    }
)
SCHEMA_DISPATCHARR_RUN_PLUGIN = SCHEMA_BASE.extend(
    {
        probatio.Required("plugin_id"): cv.string,
        probatio.Optional("data"): dict,
    }
)
SCHEMA_DISPATCHARR_PROXY_ACTION = SCHEMA_BASE.extend(
    {
        probatio.Required("action"): probatio.In(
            ["change_stream", "next_stream", "stop_stream"]
        ),
        probatio.Required("channel_id"): cv.positive_int,
    }
)
