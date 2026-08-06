"""
Lightweight utility class for structurally indenting log messages

The IndentLogger class provides a lightweight utility for implementing structurally
indented log messages. Indenting can be implemented either via context blocks, or via
managed loggers. Consult the class docstring for more details.

Class:
    IndentLogger    - Utility class for structurally indenting log messages
"""

from __future__ import annotations

import logging
from contextlib import contextmanager
from functools import wraps
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from collections.abc import Generator
    from typing import Any, Literal

    LogLevelLower = Literal["debug", "info", "warning", "error", "critical"]
    LogLevelUpper = Literal["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"]
    LogLevelStr = LogLevelLower | LogLevelUpper | str
    LogLevelLike = int | LogLevelStr

__all__ = ["IndentLogger"]


class IndentLogger:
    """
    Utility class for implementing structurally indented log messages

    Typical workflow is to (1) initialize an IndentLogger object for a given logger,
    then (2) use `with logger.indent()` context managers to log indented messages for
    various subtasks, and then (3) call the IndentLogger's logging methods (debug, info,
    warning, etc) to log indented messages at the appropriate level.

    Users who do not want/need context managers for different indent levels can also
    use the `IndentLogger.indented()` method instead of the context manager syntax
    discussed above. This method returns an IndentLogger object for the next indent
    level, which can then be used to log indented messages for a given set of steps.

    Properties:
        logger          - The logging.Logger object that will be logged to
        indent_string   - The string used to represent one level of indenting
        indent_level    - The number of indent levels appearing before a log message

    Dunders:
        __init__        - Creates a new IndentLogger object
        __repr__        - String representation of an IndentLogger object

    Indenting:
        indent          - Increments the indent level by 1 within a context block
        indented        - Returns a new IndentLogger object at the next indent level

    Logging:
        log             - Logs an indented message at a given log level
        debug           - Logs an indented message at the DEBUG level
        info            - Logs an indented message at the INFO level
        warning         - Logs an indented message at the WARNING level
        error           - Logs an indented message at the ERROR level
        critical        - Logs an indented message at the CRITICAL level

    Decorators:
        block           - Runs a function within an indented log record block
    """

    #####
    # Attributes
    #####

    _logger: logging.Logger = None
    _indent_level: int = None
    _indent_string = str = None

    #####
    # Properties
    #####

    @property
    def logger(self) -> logging.Logger:
        "Returns the logging.Logger object that indented messages are emitted to"
        return self._logger

    @property
    def indent_level(self) -> int:
        "Returns the current number of indent levels"
        return self._indent_level

    @property
    def indent_string(self) -> str:
        "Returns the string used to represent 1 level of indenting"
        return self._indent_string

    #####
    # Dunders
    #####

    def __init__(
        self,
        logger: str | logging.Logger | IndentLogger,
        indent_level: int = 0,
        indent_string: str = "    ",
    ) -> None:
        """
        Creates a new IndentLogger object

        IndentLogger(logger)
        IndentLogger(logger, indent_level)
        IndentLogger(logger, indent_level, indent_string)
        Returns an IndentLogger for the indicated logger. The `logger` may be a logger
        name (string), a logging.Logger object, or another IndentLogger object.

        By default, the indent level will be set to 0. Use `indent_level` to specify a
        different indent level instead.

        The default indent string is 4 spaces. Use `indent_string` to use a different
        string instead. Note that this string is the string used to represent a single
        level of indenting.

        Args:
            logger: Specifies the logging.Logger object that indented messages will be
                emitted to. May be a logger name (string), logging.Logger object, or
                another IndentLogger
            indent_level: The number of indent levels that should appear before logged
                messages. Defaults to 0.
            indent_string: The string used to represent a single level of indenting.
                Defaults to 4 spaces ("    ")
        """

        # Validate logger
        if isinstance(logger, str):
            logger = logging.getLogger(logger)
        elif isinstance(logger, IndentLogger):
            logger = logger.logger
        elif not isinstance(logger, logging.Logger):
            raise TypeError(
                "logger must be a string, logging.Logger, or IndentLogger object"
            )
        self._logger = logger

        # Validate indent level
        if not isinstance(indent_level, int):
            raise TypeError("indent_level must be an int")
        elif indent_level < 0:
            raise ValueError("indent_level cannot be less than 0")
        self._indent_level = indent_level

        # Validate indent string
        if not isinstance(indent_string, str):
            raise TypeError("indent_string must be a string")
        self._indent_string = indent_string

    def __repr__(self) -> str:
        "String representation of an IndentLogger object"

        return (
            f"{self.__class__.__name__}("
            f'logger="{self.logger.name}", '
            f"indent_level={self.indent_level}, "
            f'indent_string="{self.indent_string}"'
            ")"
        )

    #####
    # Indenting
    #####

    @contextmanager
    def indent(self) -> Generator[None]:
        "Increments the IndentLogger's indent level by 1 within a context block"

        self._indent_level += 1
        try:
            yield None
        finally:
            self._indent_level -= 1

    def indented(self) -> IndentLogger:
        "Returns an IndentLogger at the next indent level"

        return IndentLogger(self.logger, self.indent_level + 1, self.indent_string)

    #####
    # Log levels
    #####

    def log(self, level: int, message: str) -> None:
        """
        Logs a message at the given logging level. Note that this method
        **DOES NOT** set the indent level, which is managed elsewhere.
        """

        padding = self.indent_string * self.indent_level
        self.logger.log(level, f"{padding}{message}")

    def debug(self, message: str) -> None:
        "Logs a message at the DEBUG level"

        self.log(logging.DEBUG, message)

    def info(self, message: str) -> None:
        "Logs a message at the INFO level"

        self.log(logging.INFO, message)

    def warning(self, message: str) -> None:
        "Logs a message at the WARNING level"

        self.log(logging.WARNING, message)

    def error(self, message: str) -> None:
        "Logs a message at the ERROR level"

        self.log(logging.ERROR, message)

    def critical(self, message: str) -> None:
        "Logs a message at the CRITICAL level"

        self.log(logging.CRITICAL, message)

    #####
    # Block decorator
    #####

    def block(
        self,
        starting_message: str,
        completion_message: str | None = None,
        *,
        log_level: LogLevelLike = "INFO",
    ):
        """
        Decorator that runs a function within an indented log record block

        @block(starting_message)
        @block(starting_message, completion_message)
        @block(..., *, log_level)
        Logs a message, increases the indent level, then runs the decorated function
        within the indented log block. Optionally logs a message at the original indent
        level upon completion. By default, logs the starting and completion messages at
        the "INFO" level. Use `log_level` to log these messages at a different level
        instead.

        Args:
            starting_message: A message to log before indenting the log record and
                running the decorated function.
            completion_message: An optional message to log upon completion of the
                decorated function. This message will be logged at the original
                indent level.
            log_level: The log level that the starting and completion messages should
                be logged at. May be an int, or a string indicating a standard Python
                log level name. Options include: DEBUG, INFO (default), WARNING, ERROR,
                and CRITICAL.
        """

        # Validate decorator args
        self._validate_string(starting_message, "starting_message")
        if completion_message is not None:
            self._validate_string(completion_message, "completion_message")
        log_level = self._validate_log_level(log_level)

        # Build wrapper
        def decorator(func):
            @wraps(func)
            def wrapper(*args, **kwargs):

                # Run the function within an indented log record block
                self.log(log_level, starting_message)
                with self.indent():
                    output = func(*args, **kwargs)

                # Optionally log a completion message
                if completion_message is not None:
                    self.log(log_level, completion_message)
                return output

            return wrapper

        return decorator

    @staticmethod
    def _validate_string(value: str | Any, name: str) -> None:
        "Checks that an input is a string"

        if not isinstance(value, str):
            raise TypeError(f"{name} must be a str")

    @staticmethod
    def _validate_log_level(value: LogLevelLike | Any) -> int:
        "Ensures a log level is valid"

        # Basic type check
        if not isinstance(value, (str, int)):
            raise TypeError("log_level must be str or int")

        # Integers are immediately valid
        elif isinstance(value, int):
            return value

        # Resolve strings
        else:
            levels = logging.getLevelNamesMapping()
            value = value.upper()
            if value not in levels:
                supported = ", ".join(levels)
                raise ValueError(
                    f"log_level string must be one of the following values: {supported}"
                )
            return levels[value]
