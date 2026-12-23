# Contributing

Thank you for your interest in contributing to the Meraki Dashboard Home Assistant integration!

## Getting Started

### Prerequisites

- Python 3.14.2 or later in the 3.14 line
- [uv](https://docs.astral.sh/uv/) - `just setup`, `just test` and `just lint` all run through it
- [Just](https://just.systems/) command runner
- Home Assistant development environment
- Git for version control
- A Meraki Dashboard account for testing

### Development Setup

1. **Fork and Clone**
   ```bash
   git clone https://github.com/YOUR_USERNAME/meraki-dashboard-ha.git
   cd meraki-dashboard-ha
   ```

2. **Install Dependencies**
   ```bash
   just setup
   ```

3. **Pre-commit Hooks**
   `just setup` installs them.

## Development Workflow

### Code Style

We use:
- **Ruff** for formatting, linting and import sorting
- **ty** for type checking

Run the static checks:
```bash
just lint
just typecheck
```

### Testing

Write tests for all new functionality:

```bash
# Run all tests
just test

# Run specific test file
just test filter=tests/test_sensor.py

# Run with coverage
just coverage
```

### Making Changes

1. Create a feature branch
2. Make your changes
3. Add/update tests
4. Update documentation
5. Run linting and tests
6. Submit a pull request

## Architecture Guidelines

### Adding New Sensor Support

!!! note "Scope as of v0.38.0"
    This integration supports only Meraki MT environmental sensors as of v0.38.0. The steps below
    describe how to add a *new MT metric*, not a new device family (MR/MS/MV support was removed
    and is out of scope).

1. **Define the sensor description** in `devices/mt.py`
2. **Update the data transformer** in `data/transformers.py`
3. **Add to the entity factory** in `entities/factory.py`
4. **Write comprehensive tests**

Example structure:
```python
# devices/mt.py
from homeassistant.components.sensor import SensorEntityDescription

MT_SENSOR_DESCRIPTIONS = {
    "temperature": SensorEntityDescription(
        key="temperature",
        name="Temperature",
        icon="mdi:thermometer",
    ),
}
```

### API Integration

Always use the hub pattern:

```python
# ✅ Correct
readings = await network_hub.async_get_sensor_data()

# ❌ Wrong
result = await dashboard.devices.getDevice(serial)
```

### Error Handling

Use decorators consistently:

```python
@handle_api_errors
@with_standard_retries
async def async_get_data(self):
    """Get data with proper error handling."""
    return await self._make_api_call()
```

## Testing Guidelines

### Mock Data

Use the builders in [`tests/builders/`](../tests/builders/README.md) for consistency:

```python
device = (
    MerakiDeviceBuilder().with_serial("Q2XX-XXXX-XXXX").with_type("MT").with_model("MT15").build()
)
```

## Documentation

### Code Documentation

- Add docstrings to all public methods
- Use Google style docstrings
- Include type hints

```python
def process_data(self, data: dict[str, Any]) -> list[dict]:
    """Process raw API data.

    Args:
        data: Raw API response data

    Returns:
        List of processed device dictionaries

    Raises:
        DataError: If data format is invalid
    """
```

### User Documentation

Update relevant docs when adding features:
- [`docs/device-support.md`](../docs/device-support.md) for new devices
- [`docs/getting-started.md`](../docs/getting-started.md) for new configuration options
- [`docs/faq.md`](../docs/faq.md) for common issues

## Pull Request Process

### Before Submitting

- [ ] Tests pass (`just test`)
- [ ] Linting passes (`just lint` and `just typecheck`)
- [ ] Coverage maintained (`just coverage`)
- [ ] Documentation updated

### PR Template

Fill in the [pull request template](../.github/pull_request_template.md).

## Release Process

Release tooling (release-please) owns `CHANGELOG.md` and the version in `manifest.json`. Do not edit
either by hand. Merging the release pull request tags the release, and GitHub Actions publishes it.

## Getting Help

- Open an issue for bugs
- Start a discussion for features
- Check existing issues first

## Code of Conduct

- Be respectful and inclusive
- Welcome newcomers
- Focus on constructive feedback
- Follow Home Assistant's CoC

## Recognition

Contributors are recognized in:
- Release notes
- Documentation credits
- GitHub contributors page

Thank you for contributing!
