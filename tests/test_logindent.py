import logging
from logging import getLogger

import pytest
from pytest_issues import raises

from logindent import IndentLogger


class TestInit:
    def test_string_logger(_):
        logger = IndentLogger("test")
        assert logger._logger == getLogger("test")
        assert logger._indent_level == 0
        assert logger._indent_string == "    "

    def test_logging_logger(_):
        logger = getLogger("test")
        logger = IndentLogger(logger)
        assert logger._logger == getLogger("test")
        assert logger._indent_level == 0
        assert logger._indent_string == "    "

    def test_indent_logger(_):
        logger0 = IndentLogger("test")
        logger = IndentLogger(logger0)
        assert logger._logger == getLogger("test")
        assert logger._indent_level == 0
        assert logger._indent_string == "    "

    def test_custom_level(_):
        logger = IndentLogger("test", 5)
        assert logger._logger == getLogger("test")
        assert logger._indent_level == 5
        assert logger._indent_string == "    "

    def test_custom_string(_):
        logger = IndentLogger("test", indent_string="..")
        assert logger._logger == getLogger("test")
        assert logger._indent_level == 0
        assert logger._indent_string == ".."

    @raises(
        TypeError, "logger must be a string, logging.Logger, or IndentLogger object"
    )
    def test_invalid_logger(_):
        IndentLogger(["logger1", "logger2"])

    @raises(TypeError, "indent_level must be an int")
    def test_invalid_level(_):
        IndentLogger("test", 1.0)

    @raises(ValueError, "indent_level cannot be less than 0")
    def test_negative_level(_):
        IndentLogger("test", -2)

    @raises(TypeError, "indent_string must be a string")
    def test_invalid_string(_):
        IndentLogger("test", indent_string=None)


#####
# Properties
#####


class TestLogger:
    def test_get(_):
        logger = IndentLogger("test")
        assert logger.logger == getLogger("test")

    @raises(AttributeError, "property 'logger' of 'IndentLogger' object has no setter")
    def test_set(_):
        logger = IndentLogger("test")
        logger.logger = "change.the.logger"


class TestIndentLevel:
    def test_get(_):
        logger = IndentLogger("test")
        assert logger.indent_level == 0

    @raises(
        AttributeError, "property 'indent_level' of 'IndentLogger' object has no setter"
    )
    def test_set(_):
        logger = IndentLogger("test")
        logger.indent_level = 5


class TestIndentString:
    def test_get(_):
        logger = IndentLogger("test")
        assert logger.indent_string == "    "

    @raises(
        AttributeError,
        "property 'indent_string' of 'IndentLogger' object has no setter",
    )
    def test_set(_):
        logger = IndentLogger("test")
        logger.indent_string = ".."


#####
# Serialization
#####


class TestRepr:
    def test(_):
        logger = IndentLogger("test")
        output = repr(logger)
        assert output == (
            'IndentLogger(logger="test", indent_level=0, indent_string="    ")'
        )


#####
# Indenting
#####


class TestIndent:
    def test(_):
        logger = IndentLogger("test", 5)
        with logger.indent():
            assert logger.indent_level == 6
        assert logger.indent_level == 5


class TestIndented:
    def test(_):
        logger = IndentLogger("test", 5, "..")
        indented = logger.indented()
        assert indented.logger == getLogger("test")
        assert indented.indent_level == 6
        assert indented.indent_string == ".."


#####
# Message levels
#####


class TestLog:
    def test_default_string(_, caplog):
        logger = IndentLogger("test", indent_level=2)
        logger.log(logging.INFO, "Some info")
        assert caplog.record_tuples == [("test", logging.INFO, "        Some info")]

    def test_custom_string(_, caplog):
        logger = IndentLogger("test", indent_level=1, indent_string="..")
        logger.log(logging.WARNING, "Some warning")
        assert caplog.record_tuples == [("test", logging.WARNING, "..Some warning")]


class TestDebug:
    def test(_, caplog):
        logger = IndentLogger(
            "test",
            indent_level=2,
        )
        logger.debug("Some message")
        assert caplog.record_tuples == [("test", logging.DEBUG, "        Some message")]


class TestInfo:
    def test(_, caplog):
        logger = IndentLogger(
            "test",
            indent_level=2,
        )
        logger.info("Some message")
        assert caplog.record_tuples == [("test", logging.INFO, "        Some message")]


class TestWarning:
    def test(_, caplog):
        logger = IndentLogger(
            "test",
            indent_level=2,
        )
        logger.warning("Some message")
        assert caplog.record_tuples == [
            ("test", logging.WARNING, "        Some message")
        ]


class TestError:
    def test(_, caplog):
        logger = IndentLogger(
            "test",
            indent_level=2,
        )
        logger.error("Some message")
        assert caplog.record_tuples == [("test", logging.ERROR, "        Some message")]


class TestCritical:
    def test(_, caplog):
        logger = IndentLogger(
            "test",
            indent_level=2,
        )
        logger.critical("Some message")
        assert caplog.record_tuples == [
            ("test", logging.CRITICAL, "        Some message")
        ]


#####
# Block decorator
#####


class TestValidateString:
    def test_valid(_):
        IndentLogger._validate_string("some error message", "some_param")

    @raises(TypeError, "some_param must be a str")
    def test_invalid(_):
        IndentLogger._validate_string(5, "some_param")


class TestValidateLogLevel:
    @raises(TypeError, "log_level must be str or int")
    def test_wrong_type(_):
        IndentLogger._validate_log_level(1.2)

    @pytest.mark.parametrize("level", (-10, 0, 30, 50))
    def test_int(_, level):
        output = IndentLogger._validate_log_level(level)
        assert output is level

    @pytest.mark.parametrize(
        "input, expected",
        (
            ("info", 20),
            ("INFO", 20),
            ("iNfO", 20),
            ("debug", 10),
            ("warning", 30),
            ("error", 40),
            ("CRITICAL", 50),
        ),
    )
    def test_valid_str(_, input, expected):
        output = IndentLogger._validate_log_level(input)
        assert output == expected

    @raises(
        ValueError,
        "log_level string must be one of the following values",
    )
    def test_invalid_str(_):
        IndentLogger._validate_log_level("invalid key")


class TestBlock:
    @raises(TypeError, "starting_message must be a str")
    def test_invalid_start(_):
        IndentLogger("test").block(5)

    @raises(TypeError, "completion_message must be a str")
    def test_invalid_complete(_):
        IndentLogger("test").block("starting test task", 5)

    @raises(ValueError, "log_level string must be one of the following values")
    def test_invalid_level(_):
        IndentLogger("test").block(
            "starting test task", "completed task", log_level="unsupported"
        )

    def test_start_only(_, caplog):
        logger = IndentLogger("test")

        @logger.block("Starting test task")
        def test():
            logger.debug("Running subtask")

        test()
        assert caplog.record_tuples == [
            ("test", logging.INFO, "Starting test task"),
            ("test", logging.DEBUG, "    Running subtask"),
        ]

    def test_start_complete(_, caplog):
        logger = IndentLogger("test")

        @logger.block("Starting test task", "Completed task")
        def test():
            logger.debug("Running subtask")

        test()
        assert caplog.record_tuples == [
            ("test", logging.INFO, "Starting test task"),
            ("test", logging.DEBUG, "    Running subtask"),
            ("test", logging.INFO, "Completed task"),
        ]

    def test_custom_level(_, caplog):
        logger = IndentLogger("test")

        @logger.block("Starting low-level task", "Completed task", log_level="debug")
        def test():
            logger.warning("Something bad happened!")

        test()
        assert caplog.record_tuples == [
            ("test", logging.DEBUG, "Starting low-level task"),
            ("test", logging.WARNING, "    Something bad happened!"),
            ("test", logging.DEBUG, "Completed task"),
        ]


#####
# Examples
#####


class TestExamples:
    def test_context(_, caplog):
        logger = IndentLogger("my-logger")
        logger.info("Starting task 1")
        with logger.indent():
            logger.debug("Running step 1")
            logger.debug("Running step 2")
            logger.debug("Running step 3")
            with logger.indent():
                logger.debug("Ran sub-step A")
                logger.debug("Ran sub-step B")
        logger.info("Completed task 1")

        assert caplog.record_tuples == [
            ("my-logger", logging.INFO, "Starting task 1"),
            ("my-logger", logging.DEBUG, "    Running step 1"),
            ("my-logger", logging.DEBUG, "    Running step 2"),
            ("my-logger", logging.DEBUG, "    Running step 3"),
            ("my-logger", logging.DEBUG, "        Ran sub-step A"),
            ("my-logger", logging.DEBUG, "        Ran sub-step B"),
            ("my-logger", logging.INFO, "Completed task 1"),
        ]

    def test_decorator_1(_, caplog):

        logger = IndentLogger("my-logger")

        @logger.block("Starting my task", "Completed my task")
        def my_task():
            logger.debug("Running step 1")
            with logger.indent():
                logger.debug("Ran sub-step A")
                logger.debug("Ran sub-step B")
            logger.debug("Running step 2")

        my_task()

        assert caplog.record_tuples == [
            ("my-logger", logging.INFO, "Starting my task"),
            ("my-logger", logging.DEBUG, "    Running step 1"),
            ("my-logger", logging.DEBUG, "        Ran sub-step A"),
            ("my-logger", logging.DEBUG, "        Ran sub-step B"),
            ("my-logger", logging.DEBUG, "    Running step 2"),
            ("my-logger", logging.INFO, "Completed my task"),
        ]

    def test_decorator_2(_, caplog):
        logger = IndentLogger("my-logger")

        @logger.block("Starting my low-level task", log_level="DEBUG")
        def low_task():
            logger.warning("Something bad happened!")
            logger.debug("Continued processing")

        low_task()

        assert caplog.record_tuples == [
            ("my-logger", logging.DEBUG, "Starting my low-level task"),
            ("my-logger", logging.WARNING, "    Something bad happened!"),
            ("my-logger", logging.DEBUG, "    Continued processing"),
        ]

    def test_managed(_, caplog):
        logger = IndentLogger("my-logger")
        logger.info("Starting task 1")

        task_logger = logger.indented()
        task_logger.debug("Running step 1")
        task_logger.debug("Running step 2")
        task_logger.debug("Running step 3")

        step3_logger = task_logger.indented()
        step3_logger.debug("Ran sub-step A")
        step3_logger.debug("Ran sub-step B")

        logger.info("Completed task 1")

        assert caplog.record_tuples == [
            ("my-logger", logging.INFO, "Starting task 1"),
            ("my-logger", logging.DEBUG, "    Running step 1"),
            ("my-logger", logging.DEBUG, "    Running step 2"),
            ("my-logger", logging.DEBUG, "    Running step 3"),
            ("my-logger", logging.DEBUG, "        Ran sub-step A"),
            ("my-logger", logging.DEBUG, "        Ran sub-step B"),
            ("my-logger", logging.INFO, "Completed task 1"),
        ]

    def test_custom(_, caplog):

        logger = IndentLogger("my-logger", indent_level=2, indent_string="..")

        logger.info("Starting task 1 in some running process")
        with logger.indent():
            logger.debug("Running step 1")
            logger.debug("Running step 2")
            logger.debug("Running step 3")

        assert caplog.record_tuples == [
            ("my-logger", logging.INFO, "....Starting task 1 in some running process"),
            ("my-logger", logging.DEBUG, "......Running step 1"),
            ("my-logger", logging.DEBUG, "......Running step 2"),
            ("my-logger", logging.DEBUG, "......Running step 3"),
        ]
