# folder_naming_conventions.md

This document defines the naming conventions for the directories that contain the LS-DYNA simulation results. By following these conventions, the `dynaproc` tool can automatically extract useful information (metadata) without requiring manual input.

The `dynaproc` tool parses directory names to automatically assign parameters to your simulation objects (`SimulationRun`).

## 1. Finite Mass Analysis
The directory representing a single run of a finite mass analysis must follow this format:

**Format:**
`{parachute_type}_{size}_{mass}_{initial_velocity}`

**Rules:**
- Separate each field with an underscore `_`.
- Do NOT use underscores inside the individual parameter definitions.
- Include units if desired; they will be kept as part of the string.

**Supported Parameters:**
1. `parachute_type`: Type of the parachute (e.g., `cross`, `cruz`, `round`).
2. `size`: Size of the parachute (e.g., `2m`, `1.5m`).
3. `mass`: Attached mass (e.g., `6kg`).
4. `initial_velocity`: Drop velocity or initial velocity (e.g., `6ms`).

**Examples:**
- `cross_2m_6kg_6ms`
  - Extracted: `{'parachute_type': 'cross', 'size': '2m', 'mass': '6kg', 'initial_velocity': '6ms'}`
- `round_5ft_10kg_10ms`

## 2. Infinite Mass Analysis
The directory representing a single run of an infinite mass analysis must follow this format:

**Format:**
`{parachute_type}_{size}_{flow_velocity}_{simulation_type}_{optional_additional_info}`

**Rules:**
- Separate each field with an underscore `_`.
- The first 4 fields are **mandatory**.
- Any extra fields separated by underscores after the 4th field will be lumped together into the `additional_info` field.

**Supported Parameters:**
1. `parachute_type`: Type of the parachute (e.g., `scrab`, `cross`).
2. `size`: Size of the parachute (e.g., `2m`).
3. `flow_velocity`: Velocity of the flow (e.g., `40ms`, `50ms`).
4. `simulation_type`: State of the parachute (e.g., `folded`, `inflated`).
5. `additional_info` *(optional)*: Any extra information (e.g., `test1`, `mesh_refined`).

**Examples:**
- `scrab_2m_40ms_folded`
  - Extracted: `{'parachute_type': 'scrab', 'size': '2m', 'flow_velocity': '40ms', 'simulation_type': 'folded', 'additional_info': ''}`
- `cruz_1.5m_10ms_folded_test1_new_material`
  - Extracted: `{'parachute_type': 'cruz', 'size': '1.5m', 'flow_velocity': '10ms', 'simulation_type': 'folded', 'additional_info': 'test1_new_material'}`
