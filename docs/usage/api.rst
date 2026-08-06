API Reference
=============

This page contains the full reference guide for using the ``logindent`` API.


.. _logindent:

.. py:module:: logindent


.. _IndentLogger:

.. py:class:: IndentLogger
    :module: logindent

    Utility class to implement structurally indented log messages.


Properties
----------

.. _IndentLogger.logger:

.. py:property:: IndentLogger.logger

    The `logging.Logger`_ object that indented messages will be emitted to.


.. _IndentLogger.indent_level:

.. py:property:: IndentLogger.indent_level

    An integer indicating the number of indentation strings that will be prepended to logged messages.


.. _IndentLogger.indent_string:

.. py:property:: IndentLogger.indent_string

    The string used to represent a single level of indentation.


Dunders
-------

.. _IndentLogger.__init__:

.. py:method:: IndentLogger.__init__(self, logger, indent_level=0, indent_string="    ")

    Creates a new ``IndentLogger``

    ::

        IndentLogger(logger)
        IndentLogger(logger, indent_level)
        IndentLogger(logger, indent_level, indent_string)

    Returns an IndentLogger for the indicated logger. The ``logger`` may be a logger
    name (string), a logging.Logger object, or another IndentLogger object.

    By default, the indent level will be set to 0. Use ``indent_level`` to specify a
    different indent level instead.

    The default indent string is 4 spaces. Use ``indent_string`` to use a different
    string instead. Note that this string is the string used to represent a single
    level of indenting.

    :Args:
        * **logger** (*str | logging.Logger | IndentLogger*) -- Specifies the logging.Logger object that indented messages will be emitted to. May be a logger name (string), ``logging.Logger`` object, or another ``IndentLogger``
        * **indent_level** (*int, optional*) -- The number of indent levels that should appear before logged messages. Defaults to 0.
        * **indent_string** (*str, optional*) -- The string used to represent a single level of indenting. Defaults to 4 spaces (``"    "``)


.. _IndentLogger.__repr__:

.. py:method:: IndentLogger.__repr__(self)

    Returns a string representation of an ``IndentLogger`` object.

    :Returns:
        *str* -- The string representation of the ``IndentLogger``


Indenting
---------

.. _IndentLogger.indent:

.. py:method:: IndentLogger.indent(self)

    Increments an IndentLogger's indent level by 1 within a context block.

    Example::

        logger.info("Some step")
        with logger.indent():
            logger.info("Some sub-step")

    .. code-block:: none

        INFO - Some step
        INFO -     Some sub-step


.. _IndentLogger.indented:

.. py:method:: IndentLogger.indented(self)

    Returns an ``IndentLogger`` at the next indent level.

    Example::

        logger.info("Some task")
        task_logger = logger.indented()
        task_logger.info("Some step")

    .. code-block:: none

        INFO - Some task
        INFO -    Some step


Logging Messages
----------------

.. _IndentLogger.log:

.. py:method:: IndentLogger.log(self, level, message)

    Logs a message at the given `logging level`_. Indentation will be prepended to the message before the message is emitted to logging streams.

    .. note::

        This method sets the `logging level`_. It **does not** set the indent level, which is managed by the :ref:`indent <IndentLogger.indent>` and :ref:`indented <IndentLogger.indented>` methods.

    :Args:
        * **level** (*int*) -- The `logging level`_ that the message should be logged at.
        * **message** (*str*) -- The message that should be logged


.. _IndentLogger.debug:

.. py:method:: IndentLogger.debug(self, message)

    Logs a message at the DEBUG level.

    :Args:
        * **message** (*str*) -- The message that should be logged


.. _IndentLogger.info:

.. py:method:: IndentLogger.info(self, message)

    Logs a message at the INFO level.

    :Args:
        * **message** (*str*) -- The message that should be logged


.. _IndentLogger.warning:

.. py:method:: IndentLogger.warning(self, message)

    Logs a message at the WARNING level.

    :Args:
        * **message** (*str*) -- The message that should be logged


.. _IndentLogger.error:

.. py:method:: IndentLogger.error(self, message)

    Logs a message at the ERROR level.

    :Args:
        * **message** (*str*) -- The message that should be logged


.. _IndentLogger.critical:

.. py:method:: IndentLogger.critical(self, message)

    Logs a message at the CRITICAL level.

    :Args:
        * **message** (*str*) -- The message that should be logged



.. _logging level: https://docs.python.org/3/library/logging.html#logging-levels

.. _logging.Logger: https://docs.python.org/3/library/logging.html#logger-objects


Decorator
---------

.. _IndentLogger.block:

.. py:method:: IndentLogger.block(self, starting_message, completion_message=None, *, log_level='INFO')

    Decorator that runs a function within an indented log record block

    Syntax::

        @block(starting_message)
        @block(starting_message, completion_message)
        @block(..., *, log_level)

    Logs a message, increases the indent level, then runs the decorated function within an indented log block. Optionally logs a message at the original indent level upon completion. By default, logs the starting and completion messages at the "info" level. Use ``log_level`` to log these messages at a different level instead.

    :Args:
        * **starting_message** (*str*) -- A message to log before indenting the log record and running the decorated function
        * **completion_message** (*str, optional*) -- An optional message to log upon completion of the decorated function. This message will be logged at the original indent level.
        * **log_level** (*int | str, optional*) -- The logging level at which to log the starting and completion messages. May be an int, or a string indicating a standard Python `log level <https://docs.python.org/3/library/logging.html#logging-levels>`_ name. Options include: DEBUG, INFO (default), WARNING, ERROR, and CRITICAL.
