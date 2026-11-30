# read in config
"""
Loading and saving of configuration files.

Each instrument has its own configuration, kept separate from the others:

* a configuration specification and example configuration file, in
  ``hcam_drivers/data/<instrument>/``, and
* a user directory holding the user's configuration file (``config``),
  saved applications and logs.

The functions here take the instrument name as an argument; it defaults to
``'hipercam'`` for backwards compatibility.
"""
from __future__ import absolute_import, print_function, division
import configobj
import os
import validate

try:
    from importlib import resources as importlib_resources
except Exception:
    # backport for python 3.6
    import importlib_resources


# User directory for each instrument. The hipercam one is kept as
# ~/.hdriver so that existing installations keep working.
INSTRUMENTS = {
    "hipercam": "~/.hdriver",
    "ultracam": "~/.udriver",
}


def _check_instrument(instrument):
    if instrument not in INSTRUMENTS:
        raise ValueError(
            "unknown instrument '{}'; expected one of {}".format(
                instrument, sorted(INSTRUMENTS)
            )
        )


def user_dir(instrument="hipercam"):
    """
    Returns the user directory for an instrument, e.g. ``~/.hdriver``, expanded.
    """
    _check_instrument(instrument)
    return os.path.expanduser(INSTRUMENTS[instrument])


def _data_dir(instrument):
    _check_instrument(instrument)
    return str(importlib_resources.files("hcam_drivers") / "data" / instrument)


def _configspec_file(instrument):
    return os.path.join(_data_dir(instrument), "configspec.ini")


def config_keys(instrument="hipercam"):
    """
    Returns the names of the parameters in an instrument's configuration specification.
    """
    config = configobj.ConfigObj({}, configspec=_configspec_file(instrument))
    config.validate(validate.Validator())
    return list(config.keys())


def check_user_dir(g, instrument="hipercam"):
    """
    Check directories exist for saving apps/configs etc. Create if not.
    """
    dirs = [user_dir(instrument)]
    if "app_directory" in g.cpars:
        dirs.append(os.path.expanduser(g.cpars["app_directory"]))
    if "log_file_directory" in g.cpars:
        dirs.append(os.path.expanduser(g.cpars["log_file_directory"]))
    for direc in dirs:
        if not os.path.exists(direc):
            try:
                os.makedirs(direc)
            except Exception as err:
                g.clog.warn("Failed to make directory " + str(err))


def load_config(g, instrument="hipercam"):
    """
    Populate application level globals from config file

    The config file is looked for in the following locations, in order:

    - the instrument's user directory (e.g. ``~/.hdriver/config``)
    - the package's example config for the instrument

    Values missing from the file are filled in from the configuration
    specification.
    """
    configspec_file = _configspec_file(instrument)
    paths = [user_dir(instrument), _data_dir(instrument)]

    # now load config file
    config = configobj.ConfigObj({}, configspec=configspec_file)
    for loc in paths:
        try:
            with open(os.path.join(loc, "config")) as source:
                config = configobj.ConfigObj(source, configspec=configspec_file)
            break
        except IOError:
            pass

    # validate ConfigObj, filling defaults from configspec if missing from config file
    validator = validate.Validator()
    result = config.validate(validator)
    if result is not True:
        bad = [
            key for (_, key, _) in configobj.flatten_errors(config, result)
            if key is not None
        ]
        g.clog.warn(
            "Config file validation failed for: {}".format(", ".join(bad))
        )

    # now update globals with config
    g.cpars.update(config)


def write_config(g, instrument="hipercam"):
    """
    Dump application level globals to config file

    Only the parameters in the instrument's configuration specification
    are written; other items in ``g.cpars`` (e.g. runtime state) are not.
    """
    configspec_file = _configspec_file(instrument)
    config = configobj.ConfigObj({}, configspec=configspec_file)
    config.update(
        {key: g.cpars[key] for key in config_keys(instrument) if key in g.cpars}
    )
    config.filename = os.path.join(user_dir(instrument), "config")
    try:
        config.write()
    except Exception as err:
        g.clog.warn("Could not write config file:\n" + str(err))
