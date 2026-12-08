"""Tools for Agent Courses: validate a course, describe it, test its checks."""

from agentcourses.course import SPEC_VERSION, Course, Diagnostic, Lesson, describe, load

__version__ = "1.0.0rc1"

__all__ = ["Course", "Diagnostic", "Lesson", "SPEC_VERSION", "describe", "load"]
