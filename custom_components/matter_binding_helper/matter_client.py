"""Matter server client for binding operations.

This module is a backwards-compatible facade that re-exports all public API
from the matter/ subpackage. All functionality has been refactored into
focused modules for better testability and maintainability.

Module structure:
- matter/models.py: Data classes (BindingEntry, ACLEntry, etc.)
- matter/client.py: Matter client protocol and factory
- matter/demo.py: Demo mode infrastructure
- matter/nodes.py: Node discovery and info extraction
- matter/bindings.py: Binding CRUD operations
- matter/acl.py: Access Control List operations
- matter/thermostat.py: Thermostat schedule operations
- matter/groups.py: Group operations (demo store or real fabric provisioning)
- matter/group_keys.py: Group Key Management provisioning
- matter/group_store.py: Persistent group/group-key registry
- matter/group_entities.py: Logic behind the Matter group entities
- matter/wire.py: Wire-format helpers for fabric-scoped list writes
- matter/connection.py: Optional direct Matter server connection
- matter/proprietary.py: Proprietary attribute operations
- matter/ha_registry.py: Home Assistant registry integration
- matter/utils.py: Error handling and utilities
"""

from __future__ import annotations

# ACL - Access Control List operations
from .matter.acl import (
    acl_entry_exists,
    add_acl_entry,
    build_acl_entry_for_binding,
    get_acl,
    provision_acl_for_binding,
    remove_acl_entry,
    write_acl,
)

# Bindings - binding CRUD operations
from .matter.bindings import (
    create_binding,
    delete_binding,
    get_bindings,
    provision_acls_for_existing_bindings,
    repair_group_bindings,
    verify_bindings,
)

# Client - Matter client protocol and factory
from .matter.client import (
    MatterClientProtocol,
    RealMatterClient,
    get_client,
    get_matter_client,
    get_raw_matter_client,
)

# Demo - demo mode infrastructure
from .matter.demo import (
    get_demo_acl,
    get_demo_bindings,
    get_demo_nodes,
    is_demo_mode,
)

# Groups - group operations
from .matter.groups import (
    add_to_group,
    cleanup_group_keys,
    create_group,
    delete_group,
    get_groups,
    remove_from_group,
)

# HA Registry - Home Assistant device/entity/area registry integration
from .matter.ha_registry import (
    get_entities_for_device,
    get_ha_device_info,
)

# Re-export all public API from matter/ subpackage
# This maintains backwards compatibility for existing imports
# Models - data classes
from .matter.models import (
    ACLEntry,
    ACLProvisioningResult,
    ACLTarget,
    BindingEntry,
    BindingVerificationResult,
    GroupEntry,
    OperationErrorType,
    ScheduleTransition,
    WeeklySchedule,
)

# Nodes - node discovery and info extraction
from .matter.nodes import (
    get_device_info,
    get_endpoints_info,
    get_node_name,
    get_nodes,
)

# Proprietary - vendor-specific attribute operations
from .matter.proprietary import (
    get_proprietary_attributes,
)

# Thermostat - schedule operations
from .matter.thermostat import (
    clear_thermostat_schedule,
    get_cluster_accepted_commands,
    get_thermostat_schedule,
    has_thermostat_schedule_feature,
    set_thermostat_schedule,
    supports_thermostat_schedule,
    validate_schedule_setpoints,
)

# Utils - error handling and utilities
from .matter.utils import (
    binding_matches,
    check_node_available,
    get_cluster_privilege,
    get_user_friendly_error,
    parse_error_type,
)

# Backwards compatibility aliases (underscore-prefixed versions)
_is_demo_mode = is_demo_mode
_get_demo_nodes = get_demo_nodes
_parse_error_type = parse_error_type
_get_user_friendly_error = get_user_friendly_error
_check_node_available = check_node_available
_binding_matches = binding_matches
_get_entities_for_device = get_entities_for_device
_get_ha_device_info = get_ha_device_info

__all__ = [
    "ACLEntry",
    "ACLProvisioningResult",
    "ACLTarget",
    "BindingEntry",
    "BindingVerificationResult",
    "GroupEntry",
    "MatterClientProtocol",
    "OperationErrorType",
    "RealMatterClient",
    "ScheduleTransition",
    "WeeklySchedule",
    "acl_entry_exists",
    "add_acl_entry",
    "add_to_group",
    "binding_matches",
    "build_acl_entry_for_binding",
    "check_node_available",
    "cleanup_group_keys",
    "clear_thermostat_schedule",
    "create_binding",
    "create_group",
    "delete_binding",
    "delete_group",
    "get_acl",
    "get_bindings",
    "get_client",
    "get_cluster_accepted_commands",
    "get_cluster_privilege",
    "get_demo_acl",
    "get_demo_bindings",
    "get_demo_nodes",
    "get_device_info",
    "get_endpoints_info",
    "get_entities_for_device",
    "get_groups",
    "get_ha_device_info",
    "get_matter_client",
    "get_node_name",
    "get_nodes",
    "get_proprietary_attributes",
    "get_raw_matter_client",
    "get_thermostat_schedule",
    "get_user_friendly_error",
    "has_thermostat_schedule_feature",
    "is_demo_mode",
    "parse_error_type",
    "provision_acl_for_binding",
    "provision_acls_for_existing_bindings",
    "remove_acl_entry",
    "remove_from_group",
    "repair_group_bindings",
    "set_thermostat_schedule",
    "supports_thermostat_schedule",
    "validate_schedule_setpoints",
    "verify_bindings",
    "write_acl",
]
