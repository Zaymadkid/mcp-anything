"""Standard error types for MCP-Anything harnesses."""

class MCPAnythingError(Exception):
    """Base error for MCP-Anything harnesses."""

class ProjectNotFoundError(MCPAnythingError):
    """No active project in session."""

class InvalidParameterError(MCPAnythingError):
    """Invalid tool parameter."""

class StateError(MCPAnythingError):
    """State management error (undo/redo stack empty, etc.)."""

class NotFoundError(MCPAnythingError):
    """Requested object/resource not found."""
