HiperCAM Python Driver
===================================

``hcam_drivers`` provides Python tools for interfacing with the HiperCAM and
ULTRACAM high-speed cameras. ``hcam_drivers`` is written in Python and is based
on TKinter.

Instrument GUIs
---------------

- ``hdriver``: the GUI for HiPERCAM.
- ``udriver``: the GUI for ULTRACAM, a port of the Java Udriver.

Each instrument has its own configuration, kept separate from the other's:

=========== ======================= ===========================================
Instrument  User config             Example config and specification
=========== ======================= ===========================================
HiPERCAM    ``~/.hdriver/config``   ``hcam_drivers/data/hipercam/``
ULTRACAM    ``~/.udriver/config``   ``hcam_drivers/data/ultracam/``
=========== ======================= ===========================================

If there is no user config, the example config supplied with the package is
used. The GUIs write their config back to the user config on quitting, saving
changes made through the menus. ``udriver`` also saves the current setup to
``~/.udriver.xml`` on quitting and restores it on starting, as the Java Udriver
did.

Installation
------------

The software is written as much as possible to make use of core Python
components. The third-party requirements are:

- My own `hcam_widgets <https://github.com/HiPERCAM/hcam_widgets/>`_ package;

- `astropy <http://astropy.org/>`_, a package for astronomical calculations;

- `twisted <https://twistedmatrix.com/trac/>`_, a package for asynchronous programming;

- `autobahn <https://autobahn.readthedocs.io/en/latest/>`_, a package to use the Web Application Messaging Protocol (WAMP);  

- `tornado <http://www.tornadoweb.org/en/stable/>`_, used for file server which allows remote access to observing data;

- `pyaml <https://pypi.python.org/pypi/pyaml/>`_ and `configobj <http://configobj.readthedocs.io/en/latest/configobj.html/>`_ for loading config files and

- `pymodbus <https://github.com/riptideio/pymodbus>`_ (Python 2) or `pymodbus3 <https://pypi.python.org/pypi/pymodbus3/1.0.0>`_ (Python 3) for talking to the flow-rate monitor.


Usually, installing with pip will handle these dependencies for you, so installation is a simple matter of typing::

 pip install hcam_drivers

or if you don't have root access::

 pip install --prefix=my_own_installation_directory hcam_drivers

For more information, see:

* `The documentation <http://hcam-drivers.readthedocs.io/en/latest/>`_
* `This packages' Github code repository <https://github.com/HiPERCAM/hcam_drivers>`_

